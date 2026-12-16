class AppError(Exception):
    """Base class for errors with a message that can be shown to the client."""
    status_code = 500
    code = "APP_ERROR"

    def __init__(self, message, code=None):
        super().__init__(message)
        if code:
            self.code = code

class NCRNotFoundError(AppError):
    status_code = 404
    code = "NCR_NOT_FOUND"

class InvalidTransitionError(AppError):
    status_code = 409
    code = "INVALID_TRANSITION"

class IntakeValidationError(AppError):
    status_code = 422
    code = "INVALID_NCR"

class ContainmentValidationError(AppError):
    status_code = 422
    code = "INVALID_CONTAINMENT"

class RCAValidationError(AppError):
    status_code = 422
    code = "INVALID_RCA"

class RCAApprovalError(AppError):
    status_code = 403
    code = "RCA_APPROVAL_DENIED"

class RCAConflictError(AppError):
    status_code = 409
    code = "RCA_CONFLICT"

class CAPAValidationError(AppError):
    status_code = 422
    code = "INVALID_CAPA"

class CAPANotFoundError(AppError):
    status_code = 404
    code = "CAPA_NOT_FOUND"

class CAPAConflictError(AppError):
    status_code = 409
    code = "CAPA_CONFLICT"

class ActorError(AppError):
    status_code = 403
    code = "ACTOR_DENIED"

class ClosureError(AppError):
    status_code = 422
    code = "CLOSURE_BLOCKED"

class ReportError(AppError):
    status_code = 422
    code = "INVALID_WINDOW"

class NotificationError(AppError):
    status_code = 503
    code = "NOTIFICATION_UNAVAILABLE"