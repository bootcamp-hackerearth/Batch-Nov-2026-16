
import requests

base_url = "http://127.0.0.1:5000/api/v1/trainees"

# Test 1: Passing trainees with pagination
response = requests.get(
    base_url,
    params={
        "status": "passing",
        "page": 1,
        "per_page": 1
    }
)

print("Test 1:", response.status_code)
print(response.json())


# Test 2: Get second page
response = requests.get(
    base_url,
    params={
        "status": "passing",
        "page": 2,
        "per_page": 1
    }
)

print("Test 2:", response.status_code)
print(response.json())


# Test 3: Get all trainees without filtering
response = requests.get(base_url)

print("Test 3:", response.status_code)
print(response.json())


# Corrected output:
# GET /api/v1/trainees?status=passing&page=1&per_page=1
#
# {
#     "status": "success",
#     "data": [
#         {"id": 1, "name": "Alice", "score": 85}
#     ],
#     "page": 1,
#     "per_page": 1,
#     "total": 3,
#     "message": "Trainees retrieved"
# }