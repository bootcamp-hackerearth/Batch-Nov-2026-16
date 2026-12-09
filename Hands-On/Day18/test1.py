import requests

url = "http://127.0.0.1:5000/api/v1/trainees"

response = requests.post(
    url,
    json={
        "name": "Om",
        "age": 22
    }
)

print(response.status_code)
print(response.text)


# Test 1: Request WITH JSON body
# Input: {"name": "Om", "age": 22}
# Output: {"name": "Om", "age": 22}
# Status Code: 200

# Test 2: Request WITHOUT JSON body
# Input: No JSON body provided
# Output: None (returned as JSON null)
# Status Code: 200