
from intake.ncr import NCR
from containment.containment import Containment
from rca.rca import RCA
from capa.capa import CAPA
from audit.log import TransitionLog
from containment.hold import LotHold
from notifications.notification import Notification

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


def create_app(test_config=None):
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    # Apply test configuration before initializing the database
    if test_config:
        app.config.update(test_config)

    # Initialize database
    db.init_app(app)

    # Initialize database migrations
    migrate.init_app(app, db)

    # Register API routes
    app.register_blueprint(ncr_bp, url_prefix="/api/v1")
    app.register_blueprint(containment_bp, url_prefix="/api/v1")
    app.register_blueprint(rca_bp, url_prefix="/api/v1")
    app.register_blueprint(rca_approval_bp, url_prefix="/api/v1")
    app.register_blueprint(capa_bp, url_prefix="/api/v1")
    app.register_blueprint(capa_workflow_bp, url_prefix="/api/v1")
    app.register_blueprint(closure_bp, url_prefix="/api/v1")
    app.register_blueprint(repeat_bp, url_prefix="/api/v1")

    @app.route("/")
    def home():
        return app.send_static_file("index.html")

    @app.route("/ncrs")
    def ncr_page():
        return app.send_static_file("ncrs.html")

    @app.route("/containment")
    def containment_page():
        return app.send_static_file("containment.html")

    @app.route("/rca")
    def rca_page():
        return app.send_static_file("rca.html")

    @app.route("/rca/approve")
    def rca_approval_page():
        return app.send_static_file("rca_approval.html")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
