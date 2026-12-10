
from flask import jsonify, request
from students import students_bp


@students_bp.route("", methods=["GET"])
def get_students():
    return jsonify({
        "message": "Students list",
        "students": []
    }), 200


@students_bp.route("", methods=["POST"])
def create_student():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "error": "Request body is required"
        }), 400

    return jsonify({
        "message": "Student created",
        "student": data
    }), 201
