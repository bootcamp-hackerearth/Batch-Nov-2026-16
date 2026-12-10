import requests
BASE_URL = "http://127.0.0.1:5000"

def get_all_trainees():
    response=requests.get(f"{BASE_URL}/trainees")
    print("\nGET ALL:",response.status_code)
    print(response.json())

def get_trainee(trainee_id):
    response=requests.get(f"{BASE_URL}/trainees/{trainee_id}")
    print("\nGET BY ID:",response.status_code)
    print(response.json())

def create_trainee():
    data={
        "name": "Rahul",
        "marks": 85
    }

    response=requests.post(f"{BASE_URL}/trainees", json=data)
    print("\nPOST:",response.status_code)
    print(response.json())

def replace_trainee(trainee_id):
    data={
        "name": "Arun",
        "marks": 90
    }
    response=requests.put(f"{BASE_URL}/trainees/{trainee_id}",json=data)

    print("\nPUT:", response.status_code)
    print(response.json())


def update_trainee(trainee_id):
    data={
        "marks": 95
    }

    response=requests.patch(f"{BASE_URL}/trainees/{trainee_id}",json=data)
    print("\nPATCH:", response.status_code)
    print(response.json())

def delete_trainee(trainee_id):
    response=requests.delete(f"{BASE_URL}/trainees/{trainee_id}")
    print("\nDELETE:", response.status_code)
    if response.status_code != 204:
        print(response.json())


if __name__ == "__main__":
    create_trainee()
    get_all_trainees()
    get_trainee(1)
    replace_trainee(1)
    update_trainee(1)
    delete_trainee(1)
    get_all_trainees()
