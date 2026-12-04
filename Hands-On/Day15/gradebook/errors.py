
class GradebookError(Exception):
    """Base exception for the gradebook application."""
    pass


class RecordFormatError(GradebookError):
    """Raised when a trainee record has an invalid format."""
    pass


class ScoreRangeError(GradebookError):
    """Raised when a trainee score is outside the allowed range."""

    def __init__(self, message, payload=None):
        super().__init__(message)
        self.payload = payload
