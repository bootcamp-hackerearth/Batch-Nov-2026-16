import requests
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(message)s"
)

# GET request to fetch all users
try:
    response = requests.get(
        "https://jsonplaceholder.typicode.com/users",
        timeout=5
    )

    response.raise_for_status()

    users = response.json()

    logging.info(f"fetched {len(users)} users")

except requests.exceptions.RequestException as e:
    logging.error(f"Request failed: {e}")


# GET request to fetch user with ID 3
try:
    response = requests.get(
        "https://jsonplaceholder.typicode.com/users",
        params={"id": 3},
        timeout=5
    )

    response.raise_for_status()

    user = response.json()

    if user:
        logging.info(f"User name: {user[0]['name']}")
    else:
        logging.warning("User not found")

except requests.exceptions.RequestException as e:
    logging.error(f"Request failed: {e}")    


# POST request to create a new post
try:
    new_post = {
        "title": "Learning Python Requests",
        "body": "This is my first POST request",
        "userId": 1
    }

    response = requests.post(
        "https://jsonplaceholder.typicode.com/posts",
        json=new_post,
        timeout=5
    )

    response.raise_for_status()

    created_post = response.json()

    logging.info(
        f"Created post ID: {created_post['id']}, "
        f"Status: {response.status_code}"
    )

except requests.exceptions.RequestException as e:
    logging.error(f"Request failed: {e}")


# PUT request to update an existing post
try:
    updated_post = {
        "id": 1,
        "title": "Updated Python Requests Title",
        "body": "Learning PUT request in Python",
        "userId": 1
    }

    response = requests.put(
        "https://jsonplaceholder.typicode.com/posts/1",
        json=updated_post,
        timeout=5
    )

    response.raise_for_status()

    result = response.json()

    logging.info(
        f"Updated post ID: {result['id']}, "
        f"Title: {result['title']}, "
        f"Status: {response.status_code}"
    )

except requests.exceptions.RequestException as e:
    logging.error(f"Request failed: {e}")

# DELETE request to delete post with ID 1
try:
    response = requests.delete(
        "https://jsonplaceholder.typicode.com/posts/1",
        timeout=5
    )

    response.raise_for_status()

    logging.info(f"Deleted post ID: 1, Status: {response.status_code}")

except requests.exceptions.RequestException as e:
    logging.error(f"Request failed: {e}")    

# Failure Drill 1: Test 404 error
try:
    response = requests.get(
        "https://jsonplaceholder.typicode.com/users/9999",
        timeout=5
    )

    response.raise_for_status()

except requests.exceptions.HTTPError:
    logging.error("Bad response: 404")

except requests.exceptions.RequestException as e:
    logging.error(f"Other request error: {e}")

# Failure Drill 2: Test Timeout
try:
    response = requests.get(
        "https://jsonplaceholder.typicode.com/users",
        timeout=0.001
    )

    response.raise_for_status()

except requests.exceptions.Timeout:
    logging.error("API timed out")

except requests.exceptions.RequestException as e:
    logging.error(f"Other request error: {e}")

# Failure Drill 3: Test ConnectionError
try:
    response = requests.get(
        "https://this-domain-does-not-exist.invalid",
        timeout=5
    )

    response.raise_for_status()

except requests.exceptions.ConnectionError:
    logging.error("Connection failed: invalid host")

except requests.exceptions.RequestException as e:
    logging.error(f"Other request error: {e}")        