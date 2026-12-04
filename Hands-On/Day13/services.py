
import requests
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create one Session for the entire module
session = requests.Session()

# Set default header
session.headers.update({
    "Accept": "application/json"
})


def get_user(user_id: int) -> dict | None:
    """Get details of a single user."""

    url = f"https://jsonplaceholder.typicode.com/users/{user_id}"

    try:
        response = session.get(url, timeout=5)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to get user: {e}")
        return None


def create_post(title: str, body: str, user_id: int) -> dict:
    """Create a new post."""

    url = "https://jsonplaceholder.typicode.com/posts"

    payload = {
        "title": title,
        "body": body,
        "userId": user_id
    }

    try:
        response = session.post(url, json=payload, timeout=5)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to create post: {e}")
        return None


def get_all_users() -> list[dict]:
    """Get details of all users."""

    url = "https://jsonplaceholder.typicode.com/users"

    try:
        response = session.get(url, timeout=5)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to get all users: {e}")
        return None


# Main guard
if __name__ == "__main__":

    # Sprint 4 service functions:
    # get_all -> get_all_users()
    # get_one -> get_user()
    # create -> create_post()

    print("Getting all users:")
    print(get_all_users())

    print("\nGetting one user:")
    print(get_user(1))

    print("\nCreating a post:")
    print(create_post("Python", "Learning Python", 1))
