import logging
import requests

logging.basicConfig(level=logging.INFO)

url = "https://jsonplaceholder.typicode.com/users"

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    users = response.json()

    for user in users:
        print(f"Name: {user['name']}")
        print(f"Email: {user['email']}")
        print(f"City: {user['address']['city']}")
        print("-" * 30)

except requests.exceptions.Timeout:
    logging.error("Request timed out.")
except requests.exceptions.HTTPError as error:
    logging.error("HTTP error: %s", error)
except requests.exceptions.RequestException as error:
    logging.error("Request failed: %s", error)
except ValueError:
    logging.error("Invalid JSON response.")