from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

from langchain_core.prompts import ChatPromptTemplate

from db.query_executor import execute_query

load_dotenv(override=True)

# 1. create objct for llm
query_llm = ChatOpenAI(model="gpt-4.1")
response_llm = ChatOpenAI(model="gpt-4.1-mini")


# 2.  Create prompt template
# System (system prompt)
# human (schema)
# user 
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



# 2.  Create prompt template
# System (system prompt)
# human (schema)
# user 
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

# create output parser
output_parser = StrOutputParser()


query_chain = query_prompt | query_llm | output_parser
response_chain = response_prompt | response_llm | output_parser


# Read schema from SQL file
with open("db/schemas/departments.sql", "r") as file:
    departments = file.read()
    
with open("db/schemas/students.sql", "r") as file:
    students = file.read()


user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})


result = execute_query(query_response)

response_response = response_chain.invoke({
    "results" : result,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

response_response = response_chain.invoke({
    "results" : result,
    "user_question" : user_question
})

print(f"User Query : {user_question}")
print(f"AI Response  : {response_response}")


user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

user_question = "give me number of departments."

query_response = query_chain.invoke({
    "departments" : departments,
    "students" : students,
    "user_question" : user_question
})

query_response

result = execute_query(query_response)

