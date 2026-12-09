import requests

response=requests.get("https://jsonplaceholder.typicode.com/posts",timeout=5)
status1=response.status_code

response=requests.get("https://jsonplaceholder.typicode.com/posts",timeout=5)
status2=response.status_code

if(status1==status2):
    print("both status are identical")

#idempotency is nothing but after multiple same requests server would be same state