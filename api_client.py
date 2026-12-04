import requests
from exceptions import ApiError
BASE_URL = "https://jsonplaceholder.typicode.com"
def _request(method,path,):
    try:
        response = requests.request(method, BASE_URL + path, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        raise ApiError("The request timed out")
    except requests.exceptions.ConnectionError:
        raise ApiError("Could not connect. Check your internet")
    except requests.exceptions.HTTPError as error:
        raise ApiError(f"Server returned an error: {error}")
    except requests.exceptions.RequestException as error:
        raise ApiError(f"Request failed: {error}")
    
def get_inspectors():
    users = _request("GET", "/users")
    return {user["id"]: user["name"] for user in users}
def get_inspector_name(inspector_id):
    user = _request("GET", f"/users/{inspector_id}")
    return user["name"]