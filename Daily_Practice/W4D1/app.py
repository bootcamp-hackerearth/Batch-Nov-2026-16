
from flask import Flask, request, jsonify

app = Flask(__name__)

# Temporary data (in-memory)
trainees = [
    {"id": 1, "name": "Om", "age": 22},
    {"id": 2, "name": "Rahul", "age": 23}
]


# Hello route
@app.route("/")
def hello():
    return "Hello, Flask!"


# GET: Display all trainees
@app.route("/trainees", methods=["GET"])
def get_trainees():
    return jsonify(trainees), 200


# POST: Add a new trainee
@app.route("/trainees", methods=["POST"])
def add_trainee():

    # Get JSON data from request
    data = request.get_json(silent=True)

    # Check if JSON is valid
    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must contain valid JSON"
        }), 400

    # Check required fields
    if "name" not in data or "age" not in data:
        return jsonify({
            "error": "Name and age are required"
        }), 400

    # Validate name
    if not isinstance(data["name"], str) or not data["name"].strip():
        return jsonify({
            "error": "Name must be a non-empty string"
        }), 400

    # Validate age (bool is also an int subclass in Python)
    if type(data["age"]) is not int or data["age"] <= 0:
        return jsonify({
            "error": "Age must be a positive integer"
        }), 400

    # Create new trainee
    new_trainee = {
        "id": len(trainees) + 1,
        "name": data["name"].strip(),
        "age": data["age"]
    }

    trainees.append(new_trainee)

    return jsonify({
        "message": "Trainee added successfully",
        "trainee": new_trainee
    }), 201


if __name__ == "__main__":
    app.run(debug=True)
