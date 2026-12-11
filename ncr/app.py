from flask import Flask
from ncr.api.ncrs import ncr_bp
from ncr.config import DATABASE_URL

def create_app(database_url=None):
    app = Flask(__name__)
    app.config["DATABASE_URL"] = database_url or DATABASE_URL
    app.register_blueprint(ncr_bp)
    return app