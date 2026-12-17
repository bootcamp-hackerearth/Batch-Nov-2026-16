
from flask import Blueprint, request, jsonify
from sqlalchemy import select, func

from api.extension import db
from api.models import Trainee
from api.exceptions import TraineeNotFoundError


# Create trainees Blueprint
trainees_bp = Blueprint("trainees", __name__)


# --------------------------------------------------
# Response envelope helpers
# --------------------------------------------------

def success(data=None, message=None, code=200):
    body = {
        "status": "success",
        "data": data
    }

    if message:
        body["message"] = message

    return jsonify(body), code


def failure(message: str, code: int = 400):
    return jsonify({
        "status": "error",
        "data": None,
        "message": message
    }), code


# --------------------------------------------------
# Serialization helper
# --------------------------------------------------

def trainee_to_dict(trainee):
    return {
        "id": trainee.id,
        "name": trainee.name,
        "score": trainee.score,
        "joined": (
            trainee.joined.isoformat()
            if trainee.joined else None
        )
    }


# --------------------------------------------------
# Validation helper
# --------------------------------------------------

def validate_trainee_payload(data: dict | None) -> str | None:

    if data is None:
        return "request body is required"

    if not isinstance(data, dict):
        return "request body must be a JSON object"

    if "name" not in data or "score" not in data:
        return "name and score are required fields"

    if not isinstance(data["name"], str) or not data["name"].strip():
        return "name must be a non-empty string"

    score = data["score"]

    if isinstance(score, bool) or not isinstance(score, int):
        return "score must be an integer"

    if not 0 <= score <= 100:
        return f"score must be 0-100, got {score}"

    return None


# --------------------------------------------------
# Request logging
# --------------------------------------------------

@trainees_bp.before_request
def log_trainee_request():
    print("Trainees Blueprint:", request.method, request.path)


# --------------------------------------------------
# 1. List all trainees (GET)
# --------------------------------------------------

@trainees_bp.route("", methods=["GET"])
def list_trainees():

    status = request.args.get("status")

    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    if page < 1 or per_page < 1:
        return failure("page and per_page must be positive integers")

    query = select(Trainee)

    filters = []

    if status == "passing":
        filters.append(Trainee.score >= 60)

    if filters:
        query = query.where(*filters)

    count_query = select(func.count()).select_from(Trainee)

    if filters:
        count_query = count_query.where(*filters)

    total = db.session.execute(count_query).scalar_one()

    start = (page - 1) * per_page

    query = query.limit(per_page).offset(start)

    result = db.session.execute(query)

    trainees = result.scalars().all()

    data = [
        trainee_to_dict(trainee)
        for trainee in trainees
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
# 2. Get one trainee (GET)
# Assignment 2: Custom exception
# --------------------------------------------------

@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):

    trainee = db.session.get(Trainee, trainee_id)

    if trainee is None:
        raise TraineeNotFoundError("Trainee not found")

    return success(
        data=trainee_to_dict(trainee),
        message="Trainee retrieved"
    )


# --------------------------------------------------
# 3. Create trainee (POST)
# --------------------------------------------------

@trainees_bp.route("", methods=["POST"])
def create_trainee():

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, code=400)

    new_trainee = Trainee(
        name=data["name"].strip(),
        score=data["score"]
    )

    db.session.add(new_trainee)

    db.session.commit()

    return success(
        data=trainee_to_dict(new_trainee),
        message="Trainee created",
        code=201
    )


# --------------------------------------------------
# 4. Replace trainee (PUT)
# --------------------------------------------------

@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id):

    trainee = db.session.get(Trainee, trainee_id)

    if trainee is None:
        return failure("Trainee not found", code=404)

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, code=400)

    trainee.name = data["name"].strip()
    trainee.score = data["score"]

    db.session.commit()

    return success(
        data=trainee_to_dict(trainee),
        message="Trainee replaced"
    )


# --------------------------------------------------
# 5. Update trainee (PATCH)
# --------------------------------------------------

@trainees_bp.route("/<int:trainee_id>", methods=["PATCH"])
def update_trainee(trainee_id):

    trainee = db.session.get(Trainee, trainee_id)

    if trainee is None:
        return failure("Trainee not found", code=404)

    data = request.get_json(silent=True)

    if data is None:
        return failure("request body is required", code=400)

    if not isinstance(data, dict):
        return failure("request body must be a JSON object", code=400)

    allowed_fields = {"name", "score"}

    if not data:
        return failure("at least one field is required", code=400)

    if not set(data).issubset(allowed_fields):
        return failure("only name and score can be updated", code=400)

    updated_data = {
        "name": trainee.name,
        "score": trainee.score
    }

    updated_data.update(data)

    error = validate_trainee_payload(updated_data)

    if error:
        return failure(error, code=400)

    trainee.name = updated_data["name"].strip()
    trainee.score = updated_data["score"]

    db.session.commit()

    return success(
        data=trainee_to_dict(trainee),
        message="Trainee updated"
    )


# --------------------------------------------------
# 6. Delete trainee (DELETE)
# Assignment 2: Custom exception
# --------------------------------------------------

@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):

    trainee = db.session.get(Trainee, trainee_id)

    if trainee is None:
        raise TraineeNotFoundError("Trainee not found")

    db.session.delete(trainee)

    db.session.commit()

    return "", 204


# --------------------------------------------------
# Assignment 1: ORM persistence evidence
# --------------------------------------------------

# BEFORE SERVER RESTART:
# POST /api/v1/trainees
# {"name": "Om", "score": 85}
#
# Expected: 201 Created
#
# AFTER SERVER RESTART:
# GET /api/v1/trainees
#
# Expected: Om still exists in the response.
#
# Unlike Day 18's in-memory TRAINEES list,
# SQLAlchemy commits records to MySQL.
# Therefore, records survive a Flask server restart.


# --------------------------------------------------
# Assignment 2: Custom exception test evidence
# Add actual Postman responses here after testing.
# --------------------------------------------------
