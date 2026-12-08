
import requests


# ==========================================
# QUESTION 1: Prove Idempotency
# ==========================================

url = "https://jsonplaceholder.typicode.com/posts"

# Making the SAME GET request twice
get_resp1 = requests.get(url + "/1")
get_resp2 = requests.get(url + "/1")

print("\n========== GET REQUESTS ==========")

print("First GET Status:", get_resp1.status_code)
print("Second GET Status:", get_resp2.status_code)

# Checking whether both responses are identical
print("Are GET responses identical:",
      get_resp1.json() == get_resp2.json())

# GET is idempotent because repeating the same request
# produces the same result without changing server state.


# Making the SAME POST request twice with a fixed JSON body

post_data = {
    "title": "Learning Idempotency",
    "body": "Testing POST requests",
    "userId": 1
}

post_resp1 = requests.post(url, json=post_data)
post_resp2 = requests.post(url, json=post_data)

print("\n========== POST REQUESTS ==========")

print("First POST Status:", post_resp1.status_code)
print("First POST Returned ID:", post_resp1.json().get("id"))

print("Second POST Status:", post_resp2.status_code)
print("Second POST Returned ID:", post_resp2.json().get("id"))

# If two identical POST requests create different IDs,
# it demonstrates that POST is not idempotent.
# JSONPlaceholder is a fake API and does not permanently
# save new posts, so it may return the same ID each time.


# ==========================================
# QUESTION 2: Different HTTP Status Codes
# ==========================================

print("\n========== HTTP STATUS CODES ==========")

# 1. Status Code 200 - Successful GET
resp_200 = requests.get(url + "/1")

print("\n200 (2xx - Success):", resp_200.status_code)
print("Meaning: OK - Request was successful")


# 2. Status Code 201 - Successful POST
resp_201 = requests.post(url, json=post_data)

print("\n201 (2xx - Success):", resp_201.status_code)
print("Meaning: Created - Resource was created")


# 3. Status Code 404 - Missing resource
resp_404 = requests.get(url + "/999999")

print("\n404 (4xx - Client Error):", resp_404.status_code)
print("Meaning: Not Found - Resource does not exist")


# 4. Malformed JSON request - Expected 4xx response
resp_400 = requests.post(
    url,
    data="This is not valid JSON",
    headers={"Content-Type": "application/json"}
)

print("\nMalformed Request Status:", resp_400.status_code)
print("Status Family:",
      "4xx - Client Error" if 400 <= resp_400.status_code < 500
      else "Check actual response")
print("Meaning: Bad Request (400) if the server rejects the malformed JSON")


# ==========================================
# QUESTION 3: Classify Status Codes
# ==========================================

def classify_status(code: int) -> str:
    first_digit = code // 100

    if first_digit == 2:
        return "success"

    elif first_digit == 4:
        return "client error"

    elif first_digit == 5:
        return "server error"

    else:
        return "unknown"


print("\n========== STATUS CLASSIFICATION ==========")

# Testing all the status codes triggered above
print("Status 200:", classify_status(resp_200.status_code))
print("Status 201:", classify_status(resp_201.status_code))
print("Status 404:", classify_status(resp_404.status_code))
print("Malformed Request:", classify_status(resp_400.status_code))
