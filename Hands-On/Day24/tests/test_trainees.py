from api.exceptions import (
    TraineeError,
    TraineeValidationError,
    TraineeBusinessRuleError
)
# Assignment 4 - Complete Test Suite

BASE_URL = "/api/v1/trainees"


def test_trainee_lifecycle(client):
    # STEP 1: CREATE a trainee
    create_response = client.post(
        BASE_URL,
        json={
            "name": "Test Trainee",
            "score": 85
        }
    )

    assert create_response.status_code == 201

    create_data = create_response.get_json()

    assert create_data["status"] == "success"
    assert create_data["message"] == "Trainee created"
    assert create_data["data"]["name"] == "Test Trainee"
    assert create_data["data"]["score"] == 85

    trainee_id = create_data["data"]["id"]

    # STEP 2: GET the created trainee
    get_response = client.get(f"{BASE_URL}/{trainee_id}")

    assert get_response.status_code == 200

    get_data = get_response.get_json()

    assert get_data["status"] == "success"
    assert get_data["message"] == "Trainee retrieved"
    assert get_data["data"]["id"] == trainee_id
    assert get_data["data"]["name"] == "Test Trainee"
    assert get_data["data"]["score"] == 85

    # STEP 3: UPDATE the trainee
    update_response = client.put(
        f"{BASE_URL}/{trainee_id}",
        json={
            "name": "Updated Trainee",
            "score": 95
        }
    )

    assert update_response.status_code == 200

    update_data = update_response.get_json()

    assert update_data["status"] == "success"
    assert update_data["message"] == "Trainee replaced"
    assert update_data["data"]["name"] == "Updated Trainee"
    assert update_data["data"]["score"] == 95

    # STEP 4: DELETE the trainee
    delete_response = client.delete(f"{BASE_URL}/{trainee_id}")

    assert delete_response.status_code == 204
    assert delete_response.data == b""

    # STEP 5: CONFIRM trainee no longer exists
    missing_response = client.get(f"{BASE_URL}/{trainee_id}")

    assert missing_response.status_code == 404

    missing_data = missing_response.get_json()

    assert missing_data["status"] == "error"
    assert missing_data["data"] is None
    assert missing_data["message"] == "Trainee not found"


# --------------------------------------------------
# Test GET all trainees - 200
# --------------------------------------------------

def test_get_all_trainees(client):
    response = client.get(BASE_URL)

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["message"] == "Trainees retrieved"
    assert data["data"] == []
    assert data["total"] == 0
    assert data["page"] == 1


# --------------------------------------------------
# Test PATCH trainee - 200
# --------------------------------------------------

def test_patch_trainee(client):
    create_response = client.post(
        BASE_URL,
        json={"name": "Rahul", "score": 70}
    )

    trainee_id = create_response.get_json()["data"]["id"]

    response = client.patch(
        f"{BASE_URL}/{trainee_id}",
        json={"score": 90}
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["message"] == "Trainee updated"
    assert data["data"]["name"] == "Rahul"
    assert data["data"]["score"] == 90


# --------------------------------------------------
# Test invalid POST payload - 400
# --------------------------------------------------

def test_create_trainee_invalid_payload(client):
    response = client.post(
        BASE_URL,
        json={"name": "Rahul", "score": 150}
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["status"] == "error"
    assert data["data"] is None
    assert data["message"] == "score must be 0-100, got 150"


# --------------------------------------------------
# Test invalid pagination - 400
# --------------------------------------------------

def test_invalid_pagination(client):
    response = client.get(f"{BASE_URL}?page=0")

    assert response.status_code == 400

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "page and per_page must be positive integers"


# --------------------------------------------------
# Test PUT with missing trainee - 404
# --------------------------------------------------

def test_update_missing_trainee(client):
    response = client.put(
        f"{BASE_URL}/99999",
        json={"name": "Rahul", "score": 80}
    )

    assert response.status_code == 404

    data = response.get_json()

    assert data["status"] == "error"
    assert data["data"] is None
    assert data["message"] == "Trainee not found"


# --------------------------------------------------
# Test PATCH with missing trainee - 404
# --------------------------------------------------

def test_patch_missing_trainee(client):
    response = client.patch(
        f"{BASE_URL}/99999",
        json={"score": 80}
    )

    assert response.status_code == 404

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "Trainee not found"


# --------------------------------------------------
# Test DELETE with missing trainee - 404
# --------------------------------------------------

def test_delete_missing_trainee(client):
    response = client.delete(f"{BASE_URL}/99999")

    assert response.status_code == 404

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "Trainee not found"


# --------------------------------------------------
# REQUIRED STATUS CODE COVERAGE TABLE
# --------------------------------------------------

# Status Code | Test Function                    | Purpose
# 200          | test_get_all_trainees            | GET all
# 200          | test_trainee_lifecycle           | GET one and PUT
# 200          | test_patch_trainee               | PATCH
# 201          | test_trainee_lifecycle           | POST
# 204          | test_trainee_lifecycle           | DELETE
# 400          | test_create_trainee_invalid_payload | Invalid POST
# 400          | test_invalid_pagination          | Invalid pagination
# 404          | test_trainee_lifecycle           | GET deleted trainee
# 404          | test_update_missing_trainee      | PUT missing trainee
# 404          | test_patch_missing_trainee       | PATCH missing trainee
# 404          | test_delete_missing_trainee      | DELETE missing trainee
#
# 409 and 422 are not returned by the current trainee routes.


# --------------------------------------------------
# Test global and custom error handlers
# --------------------------------------------------

def test_error_handlers(app):
    # Prevent testing mode from propagating exceptions
    # instead of allowing Flask to handle HTTP 500.
    app.config["PROPAGATE_EXCEPTIONS"] = False

    # Temporary routes to test custom exception handlers
    def validation_error():
        raise TraineeValidationError("Invalid trainee data")

    def business_error():
        raise TraineeBusinessRuleError("Business rule failed")

    def general_error():
        raise TraineeError("General trainee error")

    def server_error():
        raise RuntimeError("Deliberate test error")

    app.add_url_rule(
        "/test-validation-error",
        view_func=validation_error
    )

    app.add_url_rule(
        "/test-business-error",
        view_func=business_error
    )

    app.add_url_rule(
        "/test-general-error",
        view_func=general_error
    )

    app.add_url_rule(
        "/test-server-error",
        view_func=server_error
    )

    client = app.test_client()

    # Global 404 handler
    response = client.get("/unknown-test-route")

    assert response.status_code == 404
    assert response.get_json()["message"] == "Resource not found"

    # Custom validation error - 400
    response = client.get("/test-validation-error")

    assert response.status_code == 400
    assert response.get_json()["message"] == "Invalid trainee data"

    # Custom business rule error - 422
    response = client.get("/test-business-error")

    assert response.status_code == 422
    assert response.get_json()["message"] == "Business rule failed"

    # Base TraineeError handler - 400
    response = client.get("/test-general-error")

    assert response.status_code == 400
    assert response.get_json()["message"] == "General trainee error"

    # Global server error handler - 500
    response = client.get("/test-server-error")

    assert response.status_code == 500
    assert response.get_json()["message"] == "Internal server error"

# ASSIGNMENT 4 - FINAL TEST EVIDENCE
#
# Command:
# python -m pytest --cov=api --cov-report=term-missing
#
# Result:
# 9 passed
# Total coverage: 91%
#
# api/errors.py: 100%
# api/exceptions.py: 100%
# api/routes/trainees.py: 88%
#
# All tests passed successfully.