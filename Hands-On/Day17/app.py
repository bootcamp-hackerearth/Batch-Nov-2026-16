
# from flask import Flask

# # Creating a Flask application
# app = Flask(__name__)

# # Creating our first route
# @app.route("/", methods=["GET"])
# def home():
#     return {"message": "Updated without debug mode!"}

# Observation:
# When debug mode is ON, Flask automatically detects changes
# and reloads the application.
#
# When debug mode is OFF, Flask does not automatically reload
# the application after code changes. We need to restart it manually.


from api import create_app

app = create_app()