
import os
from flask import Flask
from dotenv import load_dotenv

from api.extensions import db
from api.models.author import Author
from api.models.book import Book

def create_app():

    # Load environment variables from .env
    load_dotenv()

    # Create Flask application
    app = Flask(__name__)

    # Read database URL from .env
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "SQLALCHEMY_DATABASE_URI"
    )

    # Disable modification tracking
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["SQLALCHEMY_ECHO"] = True

    # Initialize SQLAlchemy with Flask
    db.init_app(app)

    return app
