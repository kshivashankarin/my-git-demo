from langchain.agents import create_agent
from dotenv import load_dotenv

from db.query_executor import execute_query

load_dotenv(override=True)


query_builder_agent = create_agent(
    model="openai:gpt-4.1-mini",
    system_prompt="""
    You are an expert SQLite SQL query generator.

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
    """
)

response_builder_agent = create_agent(
    model="openai:gpt-5.4",
    system_prompt = """
        You are an intelligent data analyst assistant.
        Understand the user's question and analyze the provided SQL query results.
        Generate an accurate, concise, and user-friendly response based only on the results.
        If no records are found, inform the user politely without making assumptions.
    """
)


def query_builder_invoke(user_msg: str):

    # Read schema from SQL file
    with open("db/schemas/departments.sql", "r") as file:
        departments = file.read()
        
    with open("db/schemas/students.sql", "r") as file:
        students = file.read()

    schema = f"""
        Departments Schema : 
        {departments}

        Students Schema : 
        {students}
    """
   
    result = query_builder_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"""
                    Schema:
                    {schema}

                    Question:
                    {user_msg}
                    """
                }
            ]
        }
    )

    return result["messages"][-1].content_blocks



def response_builder_invoke(user_msg: str, results):

    result = response_builder_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"""
                    Results:
                    {results}

                    Question:
                    {user_msg}
                    """
                }
            ]
        }
    )

    return result["messages"][-1].content_blocks

user_question = "Give me th details about Kavya Menon."

response = query_builder_invoke(user_question)

query = response[0]['text']

result = execute_query(query)

final_respose = response_builder_invoke(user_question, result)

res = final_respose[0]['text']

print("----------------Results--------------------")

print(f"User : {user_question}")
print(f"My AI : {res}")