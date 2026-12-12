import requests

url = "https://jsonplaceholder.typicode.com/posts"

new_post = {
    "title": "Learning Python Requests",
    "body": "This is my first POST request.",
    "userId": 1
}

try:
    response = requests.post(url, json=new_post, timeout=5)
    response.raise_for_status()

    print("Status Code:", response.status_code)
    print("Response:", response.json())

except requests.exceptions.Timeout:
    print("Request timed out")

except requests.exceptions.RequestException as error:
    print("API Error:", error)