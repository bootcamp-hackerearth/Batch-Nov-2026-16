class DomainError(Exception):
    """Base exception for application domain errors."""
    status_code = 422

class ValidationError(DomainError):
    """Raised when an object's data violates its validation rules."""
    status_code = 422

class RecordNotFoundError(DomainError):
    """Raised when a requested record does not exist."""
    status_code = 404

class ConflictError(DomainError):
    """Raised when an operation conflicts with the current record state."""
    status_code = 409

class InvalidTransitionError(ConflictError):
    """Raised when a requested status transition is not permitted."""

class PersistenceError(DomainError):
    """Raised when records cannot be safely loaded or saved."""
    status_code = 500