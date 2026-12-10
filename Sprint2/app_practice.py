from flask import Flask

app=Flask(__name__)

@app.route("/")
def home():
    return "<h1>Its my first flask program</h1>"

@app.route("/about")
def about():
    return "Trainee @ ust"

@app.route("/users/<id>")
def users(id):
    return f"<h3> welcome {id} </h3>"

if __name__=="__main__":
    app.run(debug=True)
