
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return {"message": "Welcome to Flask!"}


@app.route("/hello")
def hello():
    return {"message": "Hello, Flask is working!"}


if __name__ == "__main__":
    app.run(debug=True)
