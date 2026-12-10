from flask import jsonify,Flask,request

app=Flask(__name__)

def validate_trainee_payload(data):
    if data is None:
        return "Request body is required."
    
    if not isinstance(data, dict):
        return "Request body must be a JSON object."
    
    if "name" not in data or "score" not in data:
        return "Both name and score are required."
    
    if not isinstance(data["name"], str) or not data["name"].strip():
        return "Name must be a non-empty string."
    
    if type(data["score"]) is not int or not 0 <= data["score"] <= 100:
        return "Score must be an integer between 0 and 100."
    
    return None

@app.route('/trainees',methods=["POST"])
def create_trainees():
    data_from_client=request.get_json()
    error=validate_trainee_payload(data_from_client)
    
    if error:
        return jsonify({"error" :error}),400
    
    return jsonify(data_from_client),201





if __name__=="__main__":
    app.run(debug=True)