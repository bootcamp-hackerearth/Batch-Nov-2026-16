class AppError(Exception):
    """Base class for errors with a message that can be shown to the client."""
    status_code = 500

class NCRNotFoundError(AppError):
    status_code = 404

class InvalidTransitionError(AppError):
    status_code = 409

class IntakeValidationError(AppError):
    status_code = 422

class ContainmentValidationError(AppError):
    status_code = 422

class RCAValidationError(AppError):
    status_code = 422