
from flask import Blueprint, request

# Create trainees Blueprint
trainees_bp = Blueprint("trainees", __name__)

# This hook runs before every request handled by trainees_bp
@trainees_bp.before_request
def log_trainee_request():
    print("Trainees Blueprint:", request.method, request.path)

# 1. List all trainees (GET)
@trainees_bp.route("", methods=["GET"])
def list_trainees():
    status = request.args.get("status")
    print("Received status:", status)

    return {
        "message": "List trainees route",
        "status": status
    }, 200


# 2. Get one trainee (GET)
@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):
    print("Received trainee_id:", trainee_id)

    return {
        "message": "Get one trainee route",
        "trainee_id": trainee_id
    }, 200


# 3. Create trainee (POST)
@trainees_bp.route("", methods=["POST"])
def create_trainee():
    print("Create trainee route called")

    return {
        "message": "Create trainee route"
    }, 201


# 4. Replace trainee (PUT)
@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id):
    print("Received trainee_id:", trainee_id)

    return {
        "message": "Replace trainee route",
        "trainee_id": trainee_id
    }, 200


# 5. Delete trainee (DELETE)
@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):
    print("Received trainee_id:", trainee_id)

    return "", 204
