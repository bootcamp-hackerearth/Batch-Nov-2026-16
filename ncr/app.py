from flask import Flask
from ncr.api.ncrs import ncr_bp
from ncr.config import DATABASE_URL
from ncr.exceptions import AppError

def create_app(database_url=None):
    app = Flask(__name__)
    app.config["DATABASE_URL"] = database_url or DATABASE_URL
    app.register_blueprint(ncr_bp)

    @app.errorhandler(AppError)
    def handle_app_error(error):
        return {"error": str(error)}, error.status_code

    return app