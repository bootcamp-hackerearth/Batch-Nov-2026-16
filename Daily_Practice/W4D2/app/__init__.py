
from flask import Flask
from dotenv import load_dotenv
import os

from students.routes import students_bp
from app.config import DevelopmentConfig, ProductionConfig


def create_app():
    load_dotenv()

    app = Flask(__name__)

    environment = os.getenv(
        "FLASK_ENV",
        "development"
    )

    if environment == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)

    app.register_blueprint(
        students_bp,
        url_prefix="/api/students"
    )

    return app
