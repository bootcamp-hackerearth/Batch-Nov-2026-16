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

class RCAApprovalError(AppError):
    status_code = 403

class RCAConflictError(AppError):
    status_code = 409

class CAPAValidationError(AppError):
    status_code = 422

class CAPANotFoundError(AppError):
    status_code = 404

class CAPAConflictError(AppError):
    status_code = 409
