from dataclasses import dataclass
from datetime import datetime,date
from decimal import Decimal
from enum import Enum
from typing import Optional,List
from uuid import UUID
from ncr.exceptions import ValidationError

def _require_non_empty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} cannot be empty.")

def _require_aware_datetime(value: datetime, field_name: str) -> None:
    if not isinstance(value, datetime):
        raise ValidationError(f"{field_name} must be a datetime.")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValidationError(f"{field_name} must be timezone-aware.")

class Source(str, Enum):
    INCOMING = "incoming"
    IN_PROCESS = "in_process"
    FINAL = "final"
    CUSTOMER = "customer"
    AUDIT = "audit"

class Severity(str, Enum):
    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"

class Status(str, Enum):
    OPEN = "open"
    CONTAINED = "contained"
    INVESTIGATING = "investigating"
    CAPA_OPEN = "capa_open"
    VERIFYING = "verifying"
    CLOSED = "closed"

@dataclass
class NCR:
    ncr_id: UUID
    source: Source
    item_id: str
    lot_id: Optional[UUID]
    serial_no: Optional[str]
    quantity: Decimal
    severity: Severity
    description: str
    status: Status
    repeat_flag: bool
    detected_at: datetime
    detected_by: str

    def __post_init__(self) -> None:
        if not isinstance(self.ncr_id, UUID):
            raise ValidationError("NCR ID must be a UUID.")

        if not isinstance(self.source, Source):
            raise ValidationError("Invalid NCR source.")

        if not isinstance(self.severity, Severity):
            raise ValidationError("Invalid NCR severity.")

        if not isinstance(self.status, Status):
            raise ValidationError("Invalid NCR status.")

        _require_non_empty(self.item_id, "Item ID")
        _require_non_empty(self.description, "Description")
        _require_non_empty(self.detected_by, "Detected by")

        if self.lot_id is not None and not isinstance(
            self.lot_id, UUID
        ):
            raise ValidationError("Lot ID must be a UUID.")

        if self.serial_no is not None:
            _require_non_empty(self.serial_no, "Serial number")

        if self.lot_id is None and self.serial_no is None:
            raise ValidationError("Either lot ID or serial number must be provided.")

        if not isinstance(self.quantity, Decimal):
            raise ValidationError("Quantity must be a Decimal.")

        if not self.quantity.is_finite() or self.quantity <= 0:
            raise ValidationError("Quantity must be a positive number.")

        if not isinstance(self.repeat_flag, bool):
            raise ValidationError("Repeat flag must be a boolean.")

        _require_aware_datetime(self.detected_at, "Detected at")

@dataclass
class Containment:
    ncr_id: UUID
    action: str
    owner: str
    done_at: Optional[datetime]
    lot_hold: bool

    def __post_init__(self) -> None:
        if not isinstance(self.ncr_id, UUID):
            raise ValidationError("Containment NCR ID must be a UUID.")

        _require_non_empty(self.action, "Containment action")
        _require_non_empty(self.owner, "Containment owner")

        if self.done_at is not None:
            _require_aware_datetime(self.done_at, "Containment done at")

        if not isinstance(self.lot_hold, bool):
            raise ValidationError("Lot hold must be a boolean.")

class Method(str, Enum):
    FIVE_WHY = "5why"
    FISHBONE = "fishbone"

class RootCauseCategory(str, Enum):
    MAN = "man"
    MACHINE = "machine"
    MATERIAL = "material"
    METHOD = "method"
    MEASUREMENT = "measurement"
    ENVIRONMENT = "environment"

@dataclass
class RCA:
    ncr_id: UUID
    method: Method
    problem_statement: str
    cause_chain: List[str]
    root_cause_category: RootCauseCategory
    approved_by: str
    approved_at: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.ncr_id, UUID):
            raise ValidationError("RCA NCR ID must be a UUID.")

        if not isinstance(self.method, Method):
            raise ValidationError("Invalid RCA method.")

        if not isinstance(self.root_cause_category, RootCauseCategory):
            raise ValidationError("Invalid root cause category.")

        _require_non_empty(self.problem_statement, "Problem statement")
        _require_non_empty(self.approved_by, "Approved by")

        if not isinstance(self.cause_chain, list) or not self.cause_chain:
            raise ValidationError("Cause chain cannot be empty.")

        for index, cause in enumerate(self.cause_chain, start=1):
            _require_non_empty(cause, f"Cause {index}")

        _require_aware_datetime(self.approved_at, "Approved at")

class CapaType(str, Enum):
    CORRECTIVE = "corrective"
    PREVENTIVE = "preventive"

class CapaStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    IMPLEMENTED = "implemented"
    VERIFIED = "verified"
    CLOSED = "closed"

class EffectivenessResult(str, Enum):
    EFFECTIVE = "effective"
    NOT_EFFECTIVE = "not_effective"

@dataclass
class CAPA:
    capa_id: UUID
    ncr_id: UUID
    type: CapaType
    action: str
    owner: str
    due_date: date
    status: CapaStatus
    implemented_at: Optional[datetime]
    effectiveness_check_due: date
    effectiveness_result: Optional[EffectivenessResult]
    evidence_ref: Optional[str]

    def __post_init__(self) -> None:
        if not isinstance(self.capa_id, UUID):
            raise ValidationError("CAPA ID must be a UUID.")

        if not isinstance(self.ncr_id, UUID):
            raise ValidationError("CAPA NCR ID must be a UUID.")

        if not isinstance(self.type, CapaType):
            raise ValidationError("Invalid CAPA type.")

        if not isinstance(self.status, CapaStatus):
            raise ValidationError("Invalid CAPA status.")

        _require_non_empty(self.action, "CAPA action")
        _require_non_empty(self.owner, "CAPA owner")

        if not isinstance(self.due_date, date) or isinstance(self.due_date, datetime):
            raise ValidationError("CAPA due date must be a date.")

        if not isinstance(self.effectiveness_check_due, date) or isinstance(self.effectiveness_check_due, datetime):
            raise ValidationError("Effectiveness check due must be a date.")

        if self.implemented_at is not None:
            _require_aware_datetime(self.implemented_at, "Implemented at")

        if self.effectiveness_result is not None and not isinstance(self.effectiveness_result, EffectivenessResult):
            raise ValidationError("Invalid effectiveness result.")

        if self.evidence_ref is not None:
            _require_non_empty(self.evidence_ref, "Evidence reference")

class Entity(str, Enum):
    NCR = "ncr"
    CAPA = "capa"

@dataclass
class TransitionLog:
    id: int
    entity: Entity
    entity_id: UUID
    from_status: str
    to_status: str
    actor: str
    at: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.id, int) or isinstance(self.id, bool):
            raise ValidationError("Transition log ID must be an integer.")

        if self.id <= 0:
            raise ValidationError("Transition log ID must be positive.")

        if not isinstance(self.entity, Entity):
            raise ValidationError("Invalid transition log entity.")

        if not isinstance(self.entity_id, UUID):
            raise ValidationError("Entity ID must be a UUID.")

        _require_non_empty(self.from_status, "From status")
        _require_non_empty(self.to_status, "To status")
        _require_non_empty(self.actor, "Actor")
        _require_aware_datetime(self.at, "Transition timestamp")

class Role(Enum):
    QUALITY_ENGINEER = "quality_engineer"
    QUALITY_MANAGER = "quality_manager"
    PRODUCTION_ENGINEER = "production_engineer"