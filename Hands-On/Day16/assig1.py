
import requests

# ==========================================
# QUESTION 1: GET Request
# ==========================================

resp = requests.get("https://jsonplaceholder.typicode.com/posts/1")

# 1. Method
print("\nMethod:", resp.request.method)

# 2. URL / Path
print("URL / Path:", resp.request.url)

# 3. Request Headers
print("Request Headers:", dict(resp.request.headers))

# 4. Response Status Code
print("Status Code:", resp.status_code)

# 5. Response Headers
print("Response Headers:", dict(resp.headers))

# 6. Response Body
print("Response Body:", resp.json())


# ==========================================
# QUESTION 2: POST Requests
# ==========================================

url = "https://jsonplaceholder.typicode.com/posts"

post_data = {
    "title": "Learning Python Requests",
    "body": "Practicing POST requests",
    "userId": 1
}

# POST using json=
resp_json = requests.post(url, json=post_data)

print("\nPOST using json=")
print("Content-Type:", resp_json.request.headers.get("Content-Type"))

# POST using data=
resp_data = requests.post(url, data=post_data)

print("\nPOST using data=")
print("Content-Type:", resp_data.request.headers.get("Content-Type"))

# Difference:
# json= converts the Python dictionary into JSON
# and sets Content-Type to application/json.
#
# data= sends form-encoded data by default
# and sets Content-Type to application/x-www-form-urlencoded.


# ==========================================
# QUESTION 3: Content-Type and Accept Headers
# ==========================================

# Content-Type response header tells us the format
# of the body sent back by the server.

# Accept request header tells the server which
# response format we want to receive.
