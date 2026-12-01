
import os

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from deepagents.middleware import FilesystemMiddleware

from langgraph.checkpoint.memory import InMemorySaver

from dotenv import load_dotenv


load_dotenv()


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = os.path.abspath("./workspace")

os.makedirs(PROJECT_ROOT, exist_ok=True)

backend = FilesystemBackend(
    root_dir=PROJECT_ROOT,
    virtual_mode=True
)



# --------------------------------------------------
# 3. SUBAGENT 1 - CODE GENERATOR
# --------------------------------------------------

code_generator = {
    "name": "code_generator",

    "description": """
    Creates new Python files and modifies existing
    code inside the project workspace.
    """,

    "system_prompt": """
    You are a senior Python developer.

    Your responsibilities:

    1. Understand the user's coding requirement.
    2. Inspect existing project files.
    3. Generate new code.
    4. Modify existing files when required.
    5. Follow existing coding standards.
    6. Work only inside the project workspace.
    7. Report files created or modified.

    Never claim a file was modified unless
    filesystem operations succeeded.
    """,

    "tools": []
}


# --------------------------------------------------
# 4. SUBAGENT 2 - CODE REVIEWER
# --------------------------------------------------

code_reviewer = {
    "name": "code_reviewer",

    "description": """
    Reviews generated and modified code.
    Identifies bugs, security issues and improvements.
    """,

    "system_prompt": """
        You are a senior Python code reviewer.

        Review the generated code for:

        1. Syntax errors
        2. Logical errors
        3. Security vulnerabilities
        4. Exception handling
        5. Code readability
        6. Maintainability
        7. Missing validations

        Return:

        Review Status: PASS or NEEDS_CHANGES

        Issues:
        List identified issues with file names.

        Suggestions:
        Provide recommended improvements.

        Never modify any project files.
    """,

    "middleware": [
        FilesystemMiddleware(
            backend=backend,
            tools=[
                "ls",
                "read_file",
                "glob",
                "grep"
            ]
        )
    ]
}


# --------------------------------------------------
# 5. MAIN DEEPAGENT - ORCHESTRATOR
# --------------------------------------------------

agent = create_deep_agent(

    model="openai:gpt-5.4",

    backend=backend,

    checkpointer=InMemorySaver(),

    subagents=[
        code_generator,
        code_reviewer
    ],

    system_prompt="""
    You are a Code Generation Orchestrator.

    You have two subagents:

    1. code_generator
    2. code_reviewer

    Follow this workflow for every coding request.

    STEP 1:
    Understand the user's requirement.

    STEP 2:
    Delegate code generation to code_generator.

    STEP 3:
    Wait for code generation to complete.

    STEP 4:
    Delegate code review to code_reviewer.

    STEP 5:
    If issues are identified, send the review
    findings back to code_generator.

    STEP 6:
    Ask code_reviewer to review the corrections.

    Maximum correction rounds: 2.

    STEP 7:
    Return the final result.

    IMPORTANT:

    - Always review generated changes.
    - Never skip code review.
    - Reviewer must not modify files.
    - Do not modify files outside the workspace.
    - Never claim PASS without a passing review.
    - Do not execute destructive commands.
    """
)


# --------------------------------------------------
# 6. CHATBOT FUNCTION
# --------------------------------------------------

def chat(user_message, user_id="developer-103"):

    response = agent.invoke(

        {
            "messages": [
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        },

        config={
            "configurable": {
                "thread_id": user_id
            }
        }
    )

    return response["messages"][-1].content


# --------------------------------------------------
# 7. CHATBOT EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    print("\n================================")
    print("   DEEPAGENT CODE CHATBOT")
    print("================================")

    print("Project:", PROJECT_ROOT)

    print("Type 'exit' to stop.")

    while True:

        user_message = input("\nYou: ")

        if user_message.lower() in ["exit", "quit"]:
            break

        try:

            answer = chat(user_message)

            print("\nAssistant:", answer)

        except Exception as error:

            print("\nError:", str(error))
