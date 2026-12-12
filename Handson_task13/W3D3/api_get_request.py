import requests

url = "https://jsonplaceholder.typicode.com/users"

try:
    response = requests.get(url, timeout=5)
    response.raise_for_status()

    users = response.json()

    print("Status Code:", response.status_code)

    for user in users[:5]:
        print("Name:", user["name"])
        print("Email:", user["email"])
        print("----------------")

except requests.exceptions.Timeout:
    print("Request timed out")

except requests.exceptions.RequestException as error:
    print("API Error:", error)