from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from ncr.api.ncrs import ncr_bp
from ncr.config import DB_NAME, SECRET_KEY, TEST_DB_NAME, database_url
from ncr.exceptions import AppError
from ncr.models import Base

db = SQLAlchemy(model_class=Base)
migrate = Migrate()

def create_app(db_name=None):
    app = Flask(__name__)
    app.config["DB_NAME"] = db_name or DB_NAME
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url(app.config["DB_NAME"])
    db.init_app(app)
    migrate.init_app(app, db)
    app.config["SECRET_KEY"] = SECRET_KEY
    app.register_blueprint(ncr_bp)

    @app.errorhandler(AppError)
    def handle_app_error(error):
        return {"error": str(error), "code": error.code}, error.status_code
    @app.errorhandler(400)
    @app.errorhandler(415)
    def handle_bad_json(error):
        return {"error": "Expected a JSON request body.", "code": "INVALID_JSON"}, error.code

    return app

def create_test_app():
    if not DB_NAME or not TEST_DB_NAME:
        raise RuntimeError("Set DB_NAME and TEST_DB_NAME in ncr/.env.")
    if not TEST_DB_NAME.endswith("_test") or TEST_DB_NAME.casefold() == DB_NAME.casefold():
        raise RuntimeError("Set DB_NAME and a separate TEST_DB_NAME ending in _test in ncr/.env.")
    return create_app(TEST_DB_NAME)
