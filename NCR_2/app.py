
from intake.ncr import NCR
from containment.containment import Containment
from rca.rca import RCA
from capa.capa import CAPA
from audit.log import TransitionLog
from api.ncr_routes import ncr_bp
from api.containment_routes import containment_bp
from api.rca_routes import rca_bp
from api.rca_approval_routes import rca_approval_bp
from api.capa_routes import capa_bp
from api.capa_workflow_routes import capa_workflow_bp
from api.closure_routes import closure_bp
from api.repeat_routes import repeat_bp

from flask import Flask
from config import Config
from extensions import db, migrate


def create_app():
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    # Initialize database
    db.init_app(app)

    # Initialize database migrations
    migrate.init_app(app, db)

    app.register_blueprint(ncr_bp, url_prefix="/api/v1")
    app.register_blueprint(containment_bp, url_prefix="/api/v1")
    app.register_blueprint(rca_bp, url_prefix="/api/v1")
    app.register_blueprint(rca_approval_bp, url_prefix="/api/v1")
    app.register_blueprint(capa_bp, url_prefix="/api/v1")
    app.register_blueprint(capa_workflow_bp, url_prefix="/api/v1")
    app.register_blueprint(closure_bp, url_prefix="/api/v1")
    app.register_blueprint(repeat_bp, url_prefix="/api/v1")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
