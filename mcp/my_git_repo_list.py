import requests


# GitHub credentials
USERNAME = "kshivashankarin"
TOKEN = "TTT"

BASE_URL = "https://api.github.com"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json"
}


# Function 1: List all repositories
def list_repositories():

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
def create_branch(repo_name, branch_name):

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
