
import os
import re
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.checkpoint.memory import InMemorySaver

from db.query_executor import execute_query


load_dotenv(override=True)


# --------------------------------------------------
# 1. LOAD CONFIGURATION
# --------------------------------------------------

INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

if not INDEX_NAME:
    raise ValueError("PINECONE_INDEX_NAME is missing in .env")


# --------------------------------------------------
# 2. INITIALIZE MODELS
# --------------------------------------------------

# Used by the orchestrator and final response
main_llm = ChatOpenAI(model="gpt-4.1")

# Used by the SQL agent
sql_llm = ChatOpenAI(model="gpt-4.1-mini")

# Used for document embeddings
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)


# --------------------------------------------------
# 3. CONNECT TO PINECONE
# --------------------------------------------------

vector_store = PineconeVectorStore(
    index_name=INDEX_NAME,
    embedding=embeddings,
    namespace="rag-demo"
)

retriever = vector_store.as_retriever(
    search_kwargs={"k": 4}
)


# --------------------------------------------------
# 4. READ DATABASE SCHEMAS
# --------------------------------------------------

departments_schema = Path(
    "db/schemas/departments.sql"
).read_text(encoding="utf-8")

students_schema = Path(
    "db/schemas/students.sql"
).read_text(encoding="utf-8")


# --------------------------------------------------
# 5. DEFINE SHARED STATE
# --------------------------------------------------

class AgentState(MessagesState):

    user_query: str

    selected_agent: str

    retrieved_documents: str

    rag_error: str

    sql_query: str

    sql_results: str

    sql_error: str

    final_response: str


# --------------------------------------------------
# 6. HELPER FUNCTION: GET CONVERSATION HISTORY
# --------------------------------------------------

def get_history(messages):

    previous_messages = messages[:-1][-6:]

    history = []

    for message in previous_messages:

        if isinstance(message, HumanMessage):
            role = "User"
        else:
            role = "Assistant"

        history.append(
            f"{role}: {str(message.content)[:1000]}"
        )

    return "\n".join(history)


# --------------------------------------------------
# 7. ORCHESTRATOR AGENT
# --------------------------------------------------

class RouteDecision(BaseModel):

    selected_agent: Literal["RAG", "SQL", "NONE"]


router = main_llm.with_structured_output(RouteDecision)


def orchestrator_node(state: AgentState):

    user_query = state["user_query"]

    history = get_history(state["messages"])

    prompt = f"""
    You are an orchestrator responsible for selecting
    the correct agent for the user's question.

    Available agents:

    1. RAG:
       Use for questions about policies, documents,
       explanations, descriptions and document knowledge.

    2. SQL:
       Use for questions about database records,
       student counts, department details, filtering,
       grouping, aggregations and database statistics.

    3. NONE:
       Use when the question is unrelated to both
       available agents or cannot be handled by them.

    Instructions:

    - Understand the user's intent.
    - Consider previous conversation when interpreting
      follow-up questions.
    - Select exactly one agent.
    - Return only the structured routing decision.

    Conversation History:
    {history}

    Current User Question:
    {user_query}
    """

    decision = router.invoke(prompt)

    print("\nSelected Agent:", decision.selected_agent)

    return {
        "selected_agent": decision.selected_agent,

        # Clear previous results from earlier turns
        "retrieved_documents": "",
        "rag_error": "",
        "sql_query": "",
        "sql_results": "",
        "sql_error": ""
    }


# --------------------------------------------------
# 8. RAG AGENT NODE
# --------------------------------------------------

def rag_node(state: AgentState):

    print("\nRAG Agent Started")

    user_query = state["user_query"]

    history = get_history(state["messages"])

    # Include conversation history to understand
    # follow-up questions during document retrieval.

    retrieval_query = f"""
    Previous Conversation:
    {history}

    Current Question:
    {user_query}
    """

    try:

        # Retrieve relevant documents from Pinecone
        documents = retriever.invoke(retrieval_query)

        if not documents:

            return {
                "retrieved_documents": ""
            }

        # Extract document content
        context = "\n\n".join(
            [
                doc.page_content
                for doc in documents
            ]
        )

        print("Retrieved Documents:", len(documents))

        return {
            "retrieved_documents": context
        }

    except Exception as error:

        print("RAG Error:", error)

        return {
            "retrieved_documents": "",
            "rag_error": "Document retrieval failed."
        }


# --------------------------------------------------
# 9. SQL AGENT NODE
# --------------------------------------------------

def sql_node(state: AgentState):

    print("\nSQL Agent Started")

    user_query = state["user_query"]

    history = get_history(state["messages"])

    # Generate SQL using database schemas
    sql_prompt = f"""
    You are an expert SQLite SQL query generator.

    Generate a valid, read-only SQLite SELECT query.

    Rules:

    1. Use only the provided database tables and columns.
    2. Generate valid SQLite syntax.
    3. Use JOIN, GROUP BY and aggregate functions
       whenever required.
    4. Never generate INSERT, UPDATE, DELETE or
       any other data-modifying statement.
    5. Return only the SQL query.
    6. If the question cannot be answered using
       the schema, return INVALID.

    Previous Conversation:
    {history}

    Current User Question:
    {user_query}

    Department Schema:
    {departments_schema}

    Student Schema:
    {students_schema}
    """

    sql_query = sql_llm.invoke(sql_prompt).content.strip()

    # Remove markdown formatting if returned
    sql_query = sql_query.replace("```sql", "")
    sql_query = sql_query.replace("```", "")
    sql_query = sql_query.strip()

    print("Generated SQL:", sql_query)

    if sql_query.upper() == "INVALID":

        return {
            "sql_query": sql_query,
            "sql_results": ""
        }

    # Allow only read-only SELECT or WITH queries
    normalized_query = sql_query.rstrip(";").strip()

    forbidden_keywords = (
        r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|"
        r"REPLACE|ATTACH|DETACH|PRAGMA|VACUUM|"
        r"REINDEX|BEGIN|COMMIT|ROLLBACK)\b"
    )

    if (
        not re.match(r"^(SELECT|WITH)\b", normalized_query, re.I)
        or ";" in normalized_query
        or re.search(forbidden_keywords, normalized_query, re.I)
    ):

        return {
            "sql_query": sql_query,
            "sql_results": "",
            "sql_error": "Generated query failed read-only SQL validation."
        }

    try:

        # Execute SQL against the database
        sql_results = execute_query(normalized_query)

        print("SQL Results:", sql_results)

        return {
            "sql_query": normalized_query,
            "sql_results": str(sql_results)
        }

    except Exception as error:

        print("SQL Execution Error:", error)

        return {
            "sql_query": normalized_query,
            "sql_results": "",
            "sql_error": "Database query execution failed."
        }


# --------------------------------------------------
# 10. NONE NODE
# --------------------------------------------------

def none_node(state: AgentState):

    print("\nNo Suitable Agent Found")

    return {
        "retrieved_documents": "",
        "sql_results": ""
    }


# --------------------------------------------------
# 11. FINAL RESPONSE NODE
# --------------------------------------------------

def final_response_node(state: AgentState):

    print("\nFinal Response Node Started")

    selected_agent = state["selected_agent"]

    user_query = state["user_query"]

    history = get_history(state["messages"])

    # Handle unsupported questions
    if selected_agent == "NONE":

        final_response = (
            "I don't have enough information to answer "
            "your question using the available RAG documents "
            "or SQL database."
        )

    # Handle RAG response
    elif selected_agent == "RAG":

        context = state["retrieved_documents"]

        if not context:

            final_response = (
                "I don't have enough information in the "
                "available documents to answer your question."
            )

        elif state["rag_error"]:

            final_response = (
                "I couldn't retrieve the required information "
                "from the document store."
            )

        else:

            evidence = f"""
            Retrieved Documents:
            {context}
            """

            final_response = generate_final_answer(
                user_query,
                history,
                evidence
            )

    # Handle SQL response
    elif selected_agent == "SQL":

        if state["sql_query"] == "INVALID":

            final_response = (
                "The available database schema does not "
                "contain enough information to answer this question."
            )

        elif state["sql_error"]:

            final_response = (
                "I couldn't retrieve the requested information "
                "from the database."
            )

        else:

            evidence = f"""
            Generated SQL Query:
            {state["sql_query"]}

            SQL Execution Results:
            {state["sql_results"]}
            """

            final_response = generate_final_answer(
                user_query,
                history,
                evidence
            )

    else:

        final_response = (
            "I don't have enough information to answer your question."
        )

    print("\nFinal Answer:", final_response)

    return {
        "final_response": final_response,

        # Save assistant response in shared conversation history
        "messages": [
            AIMessage(content=final_response)
        ]
    }


# --------------------------------------------------
# 12. COMMON FINAL ANSWER GENERATOR
# --------------------------------------------------

def generate_final_answer(user_query, history, evidence):

    prompt = f"""
    You are a helpful data assistant.

    Answer the user's question using only the
    evidence provided below.

    Instructions:

    1. Do not make up information.
    2. Use conversation history only to understand
       the context of follow-up questions.
    3. Use the provided evidence for factual answers.
    4. If the evidence does not contain the answer,
       say that you don't have enough information.
    5. Give a clear, concise and user-friendly response.

    Conversation History:
    {history}

    User Question:
    {user_query}

    Available Evidence:
    {evidence}
    """

    response = main_llm.invoke(prompt)

    return response.content


# --------------------------------------------------
# 13. CONDITIONAL ROUTING
# --------------------------------------------------

def route_to_agent(state: AgentState):

    selected_agent = state["selected_agent"]

    if selected_agent == "RAG":
        return "rag"

    elif selected_agent == "SQL":
        return "sql"

    else:
        return "none"


# --------------------------------------------------
# 14. BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

workflow = StateGraph(AgentState)


# Register nodes
workflow.add_node("orchestrator", orchestrator_node)

workflow.add_node("rag", rag_node)

workflow.add_node("sql", sql_node)

workflow.add_node("none", none_node)

workflow.add_node("final_response", final_response_node)


# Define workflow
workflow.add_edge(START, "orchestrator")


# Conditional routing
workflow.add_conditional_edges(
    "orchestrator",
    route_to_agent,
    {
        "rag": "rag",
        "sql": "sql",
        "none": "none"
    }
)


# All agents connect to final response
workflow.add_edge("rag", "final_response")

workflow.add_edge("sql", "final_response")

workflow.add_edge("none", "final_response")


# End workflow
workflow.add_edge("final_response", END)


# --------------------------------------------------
# 15. COMPILE GRAPH WITH MEMORY
# --------------------------------------------------

memory = InMemorySaver()

app = workflow.compile(
    checkpointer=memory
)


# --------------------------------------------------
# 16. CHAT FUNCTION
# --------------------------------------------------

def chat(user_question: str, thread_id: str = "user-1"):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    initial_state = {
        "messages": [
            HumanMessage(content=user_question)
        ],

        "user_query": user_question
    }

    response = app.invoke(
        initial_state,
        config=config
    )

    return response["final_response"]


# --------------------------------------------------
# 17. TEST THE APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    print("Multi-Agent Chatbot Started!")
    print("Type 'exit' to stop.\n")

    while True:

        user_question = input("You: ")

        if user_question.lower() == "exit":
            break

        answer = chat(
            user_question,
            thread_id="demo-user"
        )

        print("\nAssistant:", answer)
        print("----------------------------------")
