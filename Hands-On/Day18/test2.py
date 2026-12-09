import requests

url = "http://127.0.0.1:5000/api/v1/trainees"


# # Test 1: Body is missing
response = requests.post(url)

print("Test 1:", response.status_code, response.text)


# # Test 2: Required fields are missing
response = requests.post(url, json={})

print("Test 2:", response.status_code, response.text)


# # Test 3: Name is empty
response = requests.post(
    url,
    json={"name": "", "score": 80}
)

print("Test 3:", response.status_code, response.text)


# # Test 4: Score is outside the allowed range
response = requests.post(
    url,
    json={"name": "Alice", "score": 200}
)
print(response.status_code)
print(response.json())

response = requests.post(
    url,
    json={"name": "Alice", "score": "eighty"}
)

print(response.status_code)
print(response.json())


# Task 2: Validation results

# Test 1: Missing body
# Output: 400 - request body is required

# Test 2: Missing name and score
# Output: 400 - name and score are required fields

# Test 3: Empty name
# Output: 400 - name must be a non-empty string

# Test 4: Score greater than 100
# Output: 400 - score must be 0-100, got 200

# Additional test: Invalid score type
# Input: {"name": "Alice", "score": "eighty"}
# Expected: 400 - score must be an integer


response = requests.post(
    url,
    json={"name": "Alice", "score": 85}
)

print("Success test:", response.status_code)
print(response.json())