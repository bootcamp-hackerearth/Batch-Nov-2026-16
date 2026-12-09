import requests

response=requests.get(" https://jsonplaceholder.typicode.com/posts/1",timeout=5)
print(response.status_code)
print(response.headers)
print("++++++++++++++++++++++++++++++++++++++++++++++++++++")
print(response.json())
data=response.json()
print("++++++++++++++++++++++++++++++++++++++++++++++++++++++++")
print(data['title'])


#exploring post
payload={
    "id":555,
    "title":"Learning post",
    "body":"http body"
}
response_json=requests.post("https://jsonplaceholder.typicode.com/posts",json=payload,timeout=5)
print(response_json.status_code)
print(response_json.headers.get("content-type"))

print("___________________________________________________________________________")

response_data=requests.post("https://jsonplaceholder.typicode.com/posts",data=payload,timeout=5)
print(response_data.status_code)
print(response_data.headers.get("content-type"))

