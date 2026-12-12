
from flask import Flask, jsonify
from flask_cors import CORS

from api.students import students_bp


def create_app():

    app = Flask(__name__)

    # Enable CORS for frontend
    CORS(
        app,
        origins=["http://localhost:5001"]
    )

    # Register Students Blueprint
    app.register_blueprint(
        students_bp,
        url_prefix="/api/v1/students"
    )

    # JSON error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": "Resource not found"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": "Method not allowed"
        }), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": "Internal server error"
        }), 500

    return app
