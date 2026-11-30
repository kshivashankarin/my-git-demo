from langchain.agents import create_agent
from langchain.tools import tool

from langgraph.checkpoint.memory import InMemorySaver  

from dotenv import load_dotenv

load_dotenv()

@tool("getFriendsList")
def get_my_friends_list():
    """Function to getmy friends list"""
    return ['Bennu', 'Keerthi', 'Krithika', 'Amutha']


import requests


# GitHub credentials
USERNAME = "kshivashankarin"
TOKEN = "XXX"

BASE_URL = "https://api.github.com"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json"
}


# Function 1: List all repositories
@tool("list_repositories")
def list_repositories():
    """Get all my repositories list"""

    url = f"{BASE_URL}/user/repos"

    params = {
        "per_page": 100,
        "page": 1,
        "visibility": "all",
        "affiliation": "owner"
    }

    repositories = []

    while True:
        response = requests.get(
            url, headers=HEADERS, params=params
        )
        response.raise_for_status()

        repos = response.json()

        if not repos:
            break

        for repo in repos:
            repositories.append(repo["name"])
            print(repo["name"])

        params["page"] += 1

    return repositories


# Function 2: Create a new branch

@tool("create_branch")
def create_branch(repo_name, branch_name):
    """create a new branch in the repo"""

    # Get repository details
    url = f"{BASE_URL}/repos/{USERNAME}/{repo_name}"

    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    default_branch = response.json()["default_branch"]

    # Get latest commit SHA
    url = f"{BASE_URL}/repos/{USERNAME}/{repo_name}/git/ref/heads/{default_branch}"

    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    sha = response.json()["object"]["sha"]

    # Create new branch
    url = f"{BASE_URL}/repos/{USERNAME}/{repo_name}/git/refs"

    data = {
        "ref": f"refs/heads/{branch_name}",
        "sha": sha
    }

    response = requests.post(
        url, headers=HEADERS, json=data
    )

    response.raise_for_status()

    print(f"Branch '{branch_name}' created successfully!")



agent = create_agent(
    model="openai:gpt-5.4",
    tools=[get_my_friends_list, create_branch, list_repositories],
    checkpointer=InMemorySaver(),
)




while True:
    user_input = input("User : ")

    if (user_input == 'stop'):
        break

    thread_config = {"configurable": {"thread_id": "1"}}
    
    result = agent.invoke(
        {"messages": [{"role": "user", "content": user_input}]},
        thread_config
        )

    filtered_result = result['messages'][-1].content

    print(f"AI : {filtered_result}")
