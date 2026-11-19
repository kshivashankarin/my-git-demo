
import os
from pathlib import Path
from dotenv import load_dotenv

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from pydantic import BaseModel

load_dotenv(override=True)
class ModelResponse(BaseModel):
    response: str
    confidence: float


# 2. Connect to Pinecone
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

vector_store = PineconeVectorStore(
    index_name=os.getenv("PINECONE_INDEX_NAME"),
    embedding=embeddings,
    namespace="rag-demo"
)


# 3. Create retriever
retriever = vector_store.as_retriever(
    search_kwargs={"k": 4}
)


# 4. Create agent
agent = create_agent(
    model="openai:gpt-4.1",
    system_prompt="""
    You are a helpful assistant chatbot.

    Answer questions using only the context provided by the user.

    If the answer is not available in the context,
    respond that you don't have enough information.

    Do not make up information.
    """,
    checkpointer=InMemorySaver(),
    response_format=ModelResponse
)


# 5. Invoke chatbot
def invoke_chat(user_msg: str, config):

    print(user_msg)
    print("----------------------------------")
    # Retrieve relevant documents from Pinecone
    relevant_docs = retriever.invoke(user_msg)
    
    
    print(relevant_docs)
    
    print("----------------------------------")
    # Extract retrieved content
    context = "\n\n".join(
        [
            doc.page_content
            for doc in relevant_docs
        ]
    )

    print(context)

    print("----------------------------------")
    # Pass retrieved context to agent
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"""
                    Context:
                    {context}

                    Question:
                    {user_msg}
                    """
                }
            ]
        },
        config=config
    )

    print(result["messages"][-1].content_blocks)

    return result["messages"][-1].content_blocks