


import requests

base_url = "http://127.0.0.1:5000/api/v1/trainees"

# Test 1: Get all trainees
response = requests.get(base_url)
print("GET all:", response.status_code)
print(response.json())

# Test 2: Get one trainee
response = requests.get(f"{base_url}/1")
print("GET one:", response.status_code)
print(response.json())

# Test 3: Create trainee
response = requests.post(
    base_url,
    json={"name": "David", "score": 88}
)
print("POST:", response.status_code)
print(response.json())


# Test 4: Replace trainee
response = requests.put(
    f"{base_url}/1",
    json={"name": "Alice Updated", "score": 95}
)
print("PUT:", response.status_code)
print(response.json())


# Test 5: Delete trainee
response = requests.delete(f"{base_url}/1")
print("DELETE:", response.status_code)
print(response.json())