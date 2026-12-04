
import logging
import requests


logger = logging.getLogger(__name__)


def fetch(trainee_id: int) -> dict | None:

    url = f"https://jsonplaceholder.typicode.com/users/{trainee_id}"

    try:
        response = requests.get(url, timeout=5)

        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout as e:
        logger.warning("API request timed out: %s", e)

    except requests.exceptions.HTTPError as e:
        logger.warning("HTTP error while fetching trainee: %s", e)

    except requests.exceptions.ConnectionError as e:
        logger.warning("Connection error: %s", e)

    except requests.exceptions.RequestException as e:
        logger.warning("Request failed: %s", e)

    except ValueError as e:
        logger.warning("Invalid JSON response: %s", e)

    return None
