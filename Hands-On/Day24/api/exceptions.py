
# Base exception for all trainee-related errors
class TraineeError(Exception):
    pass


# Used when request data is invalid
class TraineeValidationError(TraineeError):
    pass


# Used when a trainee does not exist
class TraineeNotFoundError(TraineeError):
    pass


# Used when the request violates a business rule
class TraineeBusinessRuleError(TraineeError):
    pass
