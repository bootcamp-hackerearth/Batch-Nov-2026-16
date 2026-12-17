from dotenv import load_dotenv
from flask import Flask
from app.routes.ncr_routes import ncr_bp
from app.routes.action_routes import action_bp
from app.routes.capa_routes import capa_bp
from app.routes.report_routes import report_bp

def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.register_blueprint(ncr_bp)
    app.register_blueprint(action_bp)
    app.register_blueprint(capa_bp)
    app.register_blueprint(report_bp)
    return app