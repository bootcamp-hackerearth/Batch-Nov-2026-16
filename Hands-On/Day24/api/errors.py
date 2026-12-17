
from flask import jsonify
from api.exceptions import (
    TraineeError,
    TraineeValidationError,
    TraineeNotFoundError,
    TraineeBusinessRuleError
)


def register_error_handlers(app):

    # Global 404 handler
    @app.errorhandler(404)
    def handle_404(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": "Resource not found"
        }), 404

    # Global 500 handler
    @app.errorhandler(500)
    def handle_500(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": "Internal server error"
        }), 500

    # Specific custom exception: 400
    @app.errorhandler(TraineeValidationError)
    def handle_validation_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 400

    # Specific custom exception: 404
    @app.errorhandler(TraineeNotFoundError)
    def handle_trainee_not_found(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 404

    # Specific custom exception: 422
    @app.errorhandler(TraineeBusinessRuleError)
    def handle_business_rule_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 422

    # Base handler for other TraineeError exceptions
    @app.errorhandler(TraineeError)
    def handle_trainee_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error) or "Trainee error"
        }), 400
