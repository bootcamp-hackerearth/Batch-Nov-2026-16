import requests

base_url = "http://127.0.0.1:5000/api/v1/trainees"

# Test PUT with partial data
response = requests.put(
    f"{base_url}/1",
    json={"score": 85}
)
print("PUT:", response.status_code)
print(response.json())


# Test PATCH with the same partial data
response = requests.patch(
    f"{base_url}/1",
    json={"score": 85}
)
print("PATCH:", response.status_code)
print(response.json())


# Test GET with an ID that does not exist
response = requests.get(f"{base_url}/999")
print("GET missing:", response.status_code)
print(response.json())


# Test PUT with an ID that does not exist
response = requests.put(
    f"{base_url}/999",
    json={"name": "David", "score": 90}
)
print("PUT missing:", response.status_code)
print(response.json())


# Test PATCH with an ID that does not exist
response = requests.patch(
    f"{base_url}/999",
    json={"score": 90}
)
print("PATCH missing:", response.status_code)
print(response.json())


# Test DELETE with an ID that does not exist
response = requests.delete(f"{base_url}/999")
print("DELETE missing:", response.status_code)
print(response.json())

# Test DELETE existing trainee
response = requests.delete(f"{base_url}/2")

print("DELETE existing:", response.status_code)
print("Response body:", response.text)


# PUT with {"score": 85}
# Status: 400
# {
#     "status": "error",
#     "data": None,
#     "message": "name and score are required fields"
# }

# PATCH with {"score": 85}
# Status: 200
# {
#     "status": "success",
#     "data": {
#         "id": 1,
#         "name": "Alice",
#         "score": 85
#     },
#     "message": "Trainee updated"
# }