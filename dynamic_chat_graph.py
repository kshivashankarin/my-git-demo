from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

from langchain_core.prompts import ChatPromptTemplate

from db.query_executor import execute_query

from typing import TypedDict

from langgraph.graph import StateGraph, START, END

load_dotenv(override=True)


# 1 State
class SQLAgentState(TypedDict):
    user_query: str
    department_schema: str
    student_schema: str
    sql_query: str
    sql_results: str
    final_response: str


# 1 Query Builder Agent


llm = ChatOpenAI(model="gpt-4.1-mini")

output_parser = StrOutputParser()

query_prompt = ChatPromptTemplate(
    [
        ("system", 
            """You are an expert SQLite SQL query generator.
        
                Your task is to generate a valid SQLite SQL query based on the provided database schema and the users question.
            
                Instructions:
                1. Understand the database schema, including table names, columns, and relationships.
                2. Generate a SQL query that accurately answers the users question.
                3. Use only tables and columns that exist in the provided schema.
                4. Generate SQLite-compatible SQL syntax.
                5. Use appropriate JOINs, WHERE, GROUP BY, ORDER BY, and aggregate functions when needed.
                6. Do not assume columns or tables that are not present in the schema.
                7. Return only the SQL query. Do not include explanations, markdown, or code blocks.
                8. If the question cannot be answered using the schema, return:
                        "In valid" 
                
            """),
        ("human", 
            """
                Users Question :
                    {user_question}

                Departments Schema : 
                    {departments}

                Students Schema : 
                    {students}

            """  
        )
    ]
    )

response_prompt = ChatPromptTemplate(
    [
        ("system", 
            """
                You are an intelligent data analyst assistant.
                    Understand the user's question and analyze the provided SQL query results.
                    Generate an accurate, concise, and user-friendly response based only on the results.
                    If no records are found, inform the user politely without making assumptions.
            """),
        ("human", 
            """
                Users Question :
                    {user_question}

                Results:
                    {results}

            """  
        )
    ]
    )


query_agent = query_prompt | llm | output_parser

response_agent = response_prompt | llm | output_parser


def generate_sql(state):
    sql_query = query_agent.invoke({
        "departments" : state["user_query"],
        "students" : state["department_schema"],
        "user_question" : state["student_schema"]
    })

    state["sql_query"] = sql_query

    return {
        "sql_query" : sql_query
    }



def response_builder(state):
    final_response = response_agent.invoke({
        "results" : state["sql_results"] ,
        "user_question" : state["user_query"]
    })

    state["final_response"] = final_response

    return {
        "final_response" : final_response
    }

def execute_generated_query(state):
    sql_results = execute_query(state["sql_query"])

    state["sql_results"] = sql_results

    return {
        "sql_results" : sql_results
    }



workflow = StateGraph(SQLAgentState)

workflow.add_node("generate", generate_sql)
workflow.add_node("response_build", response_builder)
workflow.add_node("execute_query", execute_generated_query)


workflow.add_edge(START, "generate")
workflow.add_edge("generate", "execute_query")
workflow.add_edge("execute_query", "response_build")
workflow.add_conditional_edges("response_build", END)

app = workflow.compile()


# Read schema from SQL file
with open("db/schemas/departments.sql", "r") as file:
    departments = file.read()
    
with open("db/schemas/students.sql", "r") as file:
    students = file.read()

initial_state = {
    "user_query": "How many students are there?",
    "department_schema": departments,
    "student_schema": students,
    "sql_query": "",
    "sql_results": "",
    "final_response": "",
}

response = app.invoke(initial_state)

print(response['final_response'])