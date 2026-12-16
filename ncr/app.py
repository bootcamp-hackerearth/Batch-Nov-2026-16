from flask import Flask
from ncr.api.ncrs import ncr_bp
from ncr.config import DB_NAME
from ncr.exceptions import AppError

def create_app(db_name=None):
    app = Flask(__name__)
    app.config["DB_NAME"] = db_name or DB_NAME
    # app.config["SECRET_KEY"] = SECRET_KEY
    app.register_blueprint(ncr_bp)

    @app.errorhandler(AppError)
    def handle_app_error(error):
        return {"error": str(error), "code": error.code}, error.status_code
    @app.errorhandler(400)
    @app.errorhandler(415)
    def handle_bad_json(error):
        return {"error": "Expected a JSON request body.", "code": "INVALID_JSON"}, error.code

    return app