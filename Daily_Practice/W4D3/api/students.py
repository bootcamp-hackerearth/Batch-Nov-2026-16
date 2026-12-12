
from flask import Blueprint, request, jsonify

students_bp = Blueprint("students", __name__)

# Temporary in-memory storage
students = [
    {
        "id": 1,
        "name": "Rahul",
        "email": "rahul@example.com",
        "age": 22
    }
]

# Generate the next student ID
next_id = 2


# --------------------------------
# Helper: Validate student payload
# --------------------------------
def validate_student(data):
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    required_fields = ["name", "email", "age"]

    for field in required_fields:
        if field not in data:
            return f"{field} is required"

    if not isinstance(data["name"], str) or not data["name"].strip():
        return "Name must be a non-empty string"

    if (
        not isinstance(data["email"], str)
        or "@" not in data["email"]
        or "." not in data["email"].split("@")[-1]
    ):
        return "Valid email is required"

    if (
        isinstance(data["age"], bool)
        or not isinstance(data["age"], int)
        or data["age"] <= 0
    ):
        return "Age must be a positive integer"

    return None


# --------------------------------
# Helper: Success response
# --------------------------------
def success(data=None, message=None, code=200):
    return jsonify({
        "status": "success",
        "data": data,
        "message": message
    }), code


# --------------------------------
# Helper: Failure response
# --------------------------------
def failure(message, code=400):
    return jsonify({
        "status": "error",
        "data": None,
        "message": message
    }), code


# --------------------------------
# GET: Retrieve all students
# --------------------------------
@students_bp.route("", methods=["GET"])
def get_students():
    return success(
        data=students,
        message="Students retrieved successfully"
    )


# --------------------------------
# GET: Retrieve student by ID
# --------------------------------
@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return failure("Student not found", 404)

    return success(
        data=student,
        message="Student retrieved successfully"
    )


# --------------------------------
# POST: Create a new student
# --------------------------------
@students_bp.route("", methods=["POST"])
def create_student():
    global next_id

    data = request.get_json(silent=True)

    error = validate_student(data)

    if error:
        return failure(error, 400)

    student = {
        "id": next_id,
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "age": data["age"]
    }

    students.append(student)
    next_id += 1

    return success(
        data=student,
        message="Student created successfully",
        code=201
    )


# --------------------------------
# PUT: Update an existing student
# --------------------------------
@students_bp.route("/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json(silent=True)

    error = validate_student(data)

    if error:
        return failure(error, 400)

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return failure("Student not found", 404)

    student["name"] = data["name"].strip()
    student["email"] = data["email"].strip()
    student["age"] = data["age"]

    return success(
        data=student,
        message="Student updated successfully"
    )


# --------------------------------
# DELETE: Remove a student
# --------------------------------
@students_bp.route("/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return failure("Student not found", 404)

    students.remove(student)

    return success(
        data=student,
        message="Student deleted successfully"
    )
