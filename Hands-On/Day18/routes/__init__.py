
from flask import Flask
from config import DevelopmentConfig, ProductionConfig
from routes.trainees import trainees_bp



def create_app(config_object="config.DevelopmentConfig") -> Flask:

    # Create Flask application
    app = Flask(__name__)

    # Load configuration using the provided config class
    app.config.from_object(config_object)

    # Load required production database URL
    if config_object == "config.ProductionConfig":
        app.config["DATABASE_URL"] = ProductionConfig.get_database_url()

    # Home route
    @app.route("/", methods=["GET"])
    def home():
        return {"message": "Hello from Flask Configuration!"}

    # Register trainees Blueprint
    app.register_blueprint(
        trainees_bp,
        url_prefix="/api/v1/trainees"
    )
    return app
  


