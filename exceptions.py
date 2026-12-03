class DefectTrackerError(Exception):
    pass
class InvalidSeverityError(DefectTrackerError):
    pass
class DefectNotFoundError(DefectTrackerError):
    pass
class InvalidStatusError(DefectTrackerError):
    pass
class StorageError(DefectTrackerError):
    pass
class ApiError(DefectTrackerError):
    pass