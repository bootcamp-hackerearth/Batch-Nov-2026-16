### 1. Generators

- A generator is a function that produces values one at a time instead of returning them all at once.
- Generators use the `yield` keyword instead of `return`.
- They remember their state between calls.
- They are memory-efficient when working with large amounts of data.

### Example

```python
def count_numbers():
    yield 1
    yield 2
    yield 3
    
for number in count_numbers():
    print(number)
```

**Output:**
```text
1
2
3
```

### 2. Requests Library

- `requests` is a Python library used to send HTTP requests.
- It allows Python programs to communicate with APIs and web servers.
- Common HTTP methods include GET, POST, PUT and DELETE.
- API responses can contain data, status codes and headers.

### Common Methods

- `requests.get()` : Retrieve data.
- `requests.post()` : Send data.
- `requests.put()` : Update data.
- `requests.delete()` : Delete data.

### Example

```python
import requests

response = requests.get(
    "https://jsonplaceholder.typicode.com/users",
    timeout=10
)

response.raise_for_status()

users = response.json()

print(users)
```

### Important Terms

- `status_code`: HTTP response status code.
- `json()`: Converts a JSON response into Python data.
- `headers`: Contains additional information about the response.
- `timeout`: Limits how long the program waits for a response.
- `raise_for_status()`: Raises an exception for unsuccessful HTTP responses.