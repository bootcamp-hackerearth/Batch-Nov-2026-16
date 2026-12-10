import requests

payload={
    "name":"Ajay",
    "marks":85
}
url="http://127.0.0.1:5000/trainees"
response=requests.post(url,json=payload,timeout=5)
print(response.status_code)
data=response.json()
print(data["name"])

