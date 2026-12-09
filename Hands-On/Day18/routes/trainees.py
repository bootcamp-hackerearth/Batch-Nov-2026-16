
from flask import Blueprint, request, jsonify
from dataclasses import dataclass, field
from datetime import datetime


# Create trainees Blueprint
trainees_bp = Blueprint("trainees", __name__)


# Response envelope helpers

def success(data=None, message=None, code=200):
    body = {'status': 'success', 'data': data}
    if message:
        body['message'] = message
    return jsonify(body), code


def failure(message: str, code: int = 400):
    return jsonify({
        'status': 'error',
        'data': None,
        'message': message
    }), code


# Trainee dataclass model

@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    # Convert Trainee object into JSON-safe dictionary
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "score": self.score,
            "joined": self.joined.isoformat()
        }


# In-memory trainees data
TRAINEES = [
    Trainee(id=1, name="Alice", score=85),
    Trainee(id=2, name="Bob", score=90),
    Trainee(id=3, name="Charlie", score=75)
]


# Find trainee using ID
def find_trainee(trainee_id: int) -> Trainee | None:
    for trainee in TRAINEES:
        if trainee.id == trainee_id:
            return trainee

    return None


# Validate trainee payload
def validate_trainee_payload(data: dict | None) -> str | None:

    # Check 1: Body must be present
    if data is None:
        return "request body is required"

    # Check 2: Body must be a JSON object
    if not isinstance(data, dict):
        return "request body must be a JSON object"

    # Check 3: Both name and score must be present
    if "name" not in data or "score" not in data:
        return "name and score are required fields"

    # Check 4: Name must be a non-empty string
    if not isinstance(data["name"], str) or not data["name"].strip():
        return "name must be a non-empty string"

    # Check 5: Score must be an integer
    score = data["score"]

    if isinstance(score, bool) or not isinstance(score, int):
        return "score must be an integer"

    # Score must be between 0 and 100
    if not 0 <= score <= 100:
        return f"score must be 0-100, got {score}"

    return None


# This hook runs before every request handled by trainees_bp
@trainees_bp.before_request
def log_trainee_request():
    print("Trainees Blueprint:", request.method, request.path)


# 1. List all trainees (GET)
@trainees_bp.route("", methods=["GET"])
def list_trainees():

    # Get query parameters
    status = request.args.get("status")
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    # Validate pagination values
    if page < 1 or per_page < 1:
        return failure("page and per_page must be positive integers")

    # Start with all trainees
    filtered_trainees = TRAINEES

    # Apply filtering BEFORE pagination
    if status == "passing":
        filtered_trainees = [
            trainee for trainee in filtered_trainees
            if trainee.score >= 60
        ]

    # Calculate total AFTER filtering
    total = len(filtered_trainees)

    # Apply pagination
    start = (page - 1) * per_page
    end = start + per_page

    paginated_trainees = filtered_trainees[start:end]

    # Convert Trainee objects into dictionaries
    data = [
        trainee.to_dict()
        for trainee in paginated_trainees
    ]

    return jsonify({
        "status": "success",
        "data": data,
        "page": page,
        "per_page": per_page,
        "total": total,
        "message": "Trainees retrieved"
    }), 200

# --------------------------------------------------
# Assignment 4: Wrong-order demonstration
# --------------------------------------------------

# WRONG APPROACH: Paginate first, then filter

# start = (page - 1) * per_page
# end = start + per_page
# paginated_trainees = TRAINEES[start:end]

# filtered_trainees = [
#     trainee for trainee in paginated_trainees
#     if trainee.score >= 60
# ]

# total = len(filtered_trainees)

# Example URL:
# /api/v1/trainees?status=passing&page=1&per_page=1

# Wrong output:
# {
#     "status": "success",
#     "data": [{"id": 1, "name": "Alice", "score": 85}],
#     "page": 1,
#     "per_page": 1,
#     "total": 1,
#     "message": "Trainees retrieved"
# }

# Problem:
# The total is 1 because we counted only the passing trainees
# on the current page. But there are actually 3 passing trainees.
# Therefore, filtering after pagination gives a misleading total.


# 2. Get one trainee (GET)
@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", code=404)

    return success(
        data=trainee.to_dict(),
        message="Trainee retrieved"
    )


# 3. Create trainee (POST)
@trainees_bp.route("", methods=["POST"])
def create_trainee():

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, code=400)

    new_trainee = Trainee(
        id=max((t.id for t in TRAINEES), default=0) + 1,
        name=data["name"],
        score=data["score"]
    )

    TRAINEES.append(new_trainee)

    return success(
        data=new_trainee.to_dict(),
        message="Trainee created",
        code=201
    )


# 4. Replace trainee (PUT)
@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", code=404)

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, code=400)

    trainee.name = data["name"]
    trainee.score = data["score"]

    return success(
        data=trainee.to_dict(),
        message="Trainee replaced"
    )


# 5. Update trainee (PATCH)
@trainees_bp.route("/<int:trainee_id>", methods=["PATCH"])
def update_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", code=404)

    data = request.get_json(silent=True)

    if data is None:
        return failure("request body is required", code=400)

    if not isinstance(data, dict):
        return failure("request body must be a JSON object", code=400)

    # Only name and score can be updated
    allowed_fields = {"name", "score"}

    if not data:
        return failure("at least one field is required", code=400)

    if not set(data).issubset(allowed_fields):
        return failure("only name and score can be updated", code=400)

    # Create a copy of the existing trainee data
    updated_data = {
        "name": trainee.name,
        "score": trainee.score
    }

    # Change only the fields supplied in the request
    updated_data.update(data)

    # Validate the complete updated data
    error = validate_trainee_payload(updated_data)

    if error:
        return failure(error, code=400)

    # Apply the validated changes
    trainee.name = updated_data["name"]
    trainee.score = updated_data["score"]

    return success(
        data=trainee.to_dict(),
        message="Trainee updated"
    )


# 6. Delete trainee (DELETE)
@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", code=404)

    TRAINEES.remove(trainee)

    return "", 204


# Serialization demonstration:
# jsonify(TRAINEES[0])
# TypeError: Object of type Trainee is not JSON serializable
#
# Fix:
# jsonify(TRAINEES[0].to_dict())


