from flask import Flask,jsonify,request


app=Flask(__name__)

class Trainee:
    def __init__(self,id,name,marks):
        self.id=id
        self.name=name
        self.marks=marks

    def to_dict(self):
        return {
            "id":self.id,
            "name":self.name,
            "marks":self.marks
        }



def validate_trainee_payload(data):
    if data is None:
        return "Request body is required."
    
    if not isinstance(data, dict):
        return "Request body must be a JSON object."
    
    if "name" not in data or "marks" not in data:
        return "Both name and marks are required."
    
    if not isinstance(data["name"], str) or not data["name"].strip():
        return "Name must be a non-empty string."
    
    if type(data["marks"]) is not int or not 0 <= data["marks"] <= 100:
        return "marks must be an integer between 0 and 100."
    
    return None

trainees={}
next_id=1

@app.route("/trainees",methods=["GET"])
def get_all():
    result=[trainee.to_dict() for trainee in trainees.values()]
    return jsonify(result),200

@app.route("/trainees/<int:trainee_id>",methods=["GET"])
def get_byid(trainee_id):
    trainee = trainees.get(trainee_id)
    if trainee is None:
        return jsonify({"error": "Trainee not found"}), 404

    return jsonify(trainee.to_dict()), 200

@app.route("/trainees",methods=["POST"])
def create_trainee():
    global next_id
    data=request.get_json(silent=True)
    error=validate_trainee_payload(data)

    if error:
        return jsonify({"error":error}), 400

    trainee_object=Trainee(next_id,data["name"],data["marks"])
    trainees[next_id]=trainee_object
    next_id+=1
    return jsonify(trainee_object.to_dict()),201


@app.route("/trainees/<int:trainee_id>",methods=["PUT"])
def replace_trainee_details(trainee_id):
    trainee=trainees.get(trainee_id)
    if trainee is None:
        return jsonify({"error": "Trainee not found"}), 404
    
    data=request.get_json(silent=True)
    error=validate_trainee_payload(data)
    
    if error:
            return jsonify({"error":error}), 400
    
    trainee.name=data["name"]
    trainee.marks=data["marks"]
    return jsonify(trainee.to_dict()),200

@app.route("/trainees/<int:trainee_id>",methods=["PATCH"])
def update(trainee_id):
    trainee=trainees.get(trainee_id)
    if trainee is None:
        return jsonify({"error":"Trainee not found"}),404
    
    data=request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    updated_data=trainee.to_dict()
    updated_data.update(data)
    updated_data.pop("id")

    error = validate_trainee_payload(updated_data)

    if error:
        return jsonify({"error": error}), 400

    if "name" in data:
        trainee.name=data["name"]
    if "marks" in data:
        trainee.marks=data["marks"]
    return jsonify(trainee.to_dict()),200

@app.route("/trainees/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):
    trainee=trainees.get(trainee_id)
    if trainee is None:
        return jsonify({"error": "Trainee not found"}), 404

    del trainees[trainee_id]
    return "", 204

if __name__=="__main__":
    app.run(debug=True)