from exceptions import InvalidSeverityError, InvalidStatusError, DefectNotFoundError
from abc import ABC,abstractmethod
from utils import log_action

SEVERITY_LEVELS = ("Low", "Medium", "High", "Critical")
STATUSES = ("Open", "In Progress", "Closed")


class Record(ABC):
    @abstractmethod
    def describe(self):
        pass


class Defect(Record):
    defect_type="Generic"
    def __init__(self,defect_id,title,severity,category,status="Open",inspector=None):
      self.defect_id = defect_id
      self.title = title
      self.severity = severity
      self.category = category
      self.status = status
      self.inspector = inspector

    @property
    def severity(self):
       return self._severity
    @severity.setter
    def severity(self,value):
       if value not in SEVERITY_LEVELS:
            raise InvalidSeverityError(f"Severity must be one of {SEVERITY_LEVELS}")
       self._severity = value

    def to_dict(self):
        return {
            "type": self.defect_type,
            "defect_id": self.defect_id,
            "title": self.title,
            "severity": self.severity,
            "category": self.category,
            "status": self.status,
            "inspector": self.inspector,
        }  

    def __str__(self):
        inspector = self.inspector or "Unassigned"
        return f"#{self.defect_id} [{self.status}] {self.title} | {self.severity} | {self.category} | {inspector}"
    
    def __repr__(self):
        return f"{self.__class__.__name__}({self.defect_id!r}, {self.title!r}, {self.severity!r})"

    def __eq__(self, other):
        return isinstance(other, Defect) and self.defect_id == other.defect_id

class ProductDefect(Defect):
    defect_type = "Product"
    def describe(self):
        return f"Product defect: {self.title} ({self.severity})"

class ProcessDefect(Defect):
    defect_type = "Process"
    def describe(self):
        return f"Process defect: {self.title} ({self.severity})"

class DefectManager:
    def __init__(self,defects=None):
        self.defects=defects if defects else []
    def __len__(self):
        return len(self.defects)
    def __iter__(self):
        return iter(self.defects)
    def next_id(self):
        return max((d.defect_id for d in self.defects), default=0) + 1

    @log_action
    def add(self,defect):
        self.defects.append(defect)

    def find(self,defect_id):
        for d in self.defects:
            if d.defect_id==defect_id:
                return d
        raise DefectNotFoundError(f"Defect {defect_id} not found")

    @log_action
    def update_status(self, defect_id, status):
        if status not in STATUSES:
            raise InvalidStatusError(f"Status must be one of {STATUSES}")
        self.find(defect_id).status = status

    @log_action
    def delete(self, defect_id):
        self.defects.remove(self.find(defect_id))

    @log_action
    def assign_inspector(self, defect_id, name):
        self.find(defect_id).inspector = name

    def group_by_status(self):
        grouped = {}
        for status in STATUSES:
            grouped[status] = []
        for defect in self.defects:
                grouped[defect.status].append(defect)
        return grouped

    def open_defects(self):
        for defect in self.defects:
            if defect.status != "Closed":
                yield defect
    