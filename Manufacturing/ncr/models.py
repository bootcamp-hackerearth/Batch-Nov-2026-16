
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone


# Allowed NCR values
ALLOWED_SOURCES = {
    "incoming",
    "in_process",
    "final",
    "customer",
    "audit",
}

ALLOWED_SEVERITIES = {
    "minor",
    "major",
    "critical",
}

# Allowed RCA values
ALLOWED_RCA_METHODS = {
    "5why",
    "fishbone",
}

ALLOWED_ROOT_CAUSE_CATEGORIES = {
    "man",
    "machine",
    "material",
    "method",
    "measurement",
    "environment",
}

# Allowed CAPA values
ALLOWED_CAPA_TYPES = {
    "corrective",
    "preventive",
}

ALLOWED_EFFECTIVENESS_RESULTS = {
    "effective",
    "not_effective",
}


class NCR:
    def __init__(
        self,
        source,
        item_id,
        severity,
        description,
        detected_by,
        quantity,
        lot_id=None,
        serial_no=None
    ):
        # Validate fixed-value fields
        if source not in ALLOWED_SOURCES:
            raise ValueError("Invalid NCR source")

        if severity not in ALLOWED_SEVERITIES:
            raise ValueError("Invalid NCR severity")

        self.ncr_id = str(uuid.uuid4())
        self.source = source
        self.item_id = item_id
        self.severity = severity
        self.description = description
        self.detected_by = detected_by
        self.quantity = quantity
        self.lot_id = lot_id
        self.serial_no = serial_no

        self.status = "open"
        self.repeat_flag = False
        self.detected_at = datetime.now(timezone.utc)


class Containment:
    def __init__(self, ncr_id, action, owner, done_at=None, lot_hold=False):
        self.ncr_id = ncr_id
        self.action = action
        self.owner = owner
        self.done_at = done_at
        self.lot_hold = lot_hold


class RCA:
    def __init__(
        self,
        ncr_id,
        method,
        problem_statement,
        cause_chain,
        root_cause_category,
        approved_by,
        approved_at=None
    ):
        # Validate fixed-value fields
        if method not in ALLOWED_RCA_METHODS:
            raise ValueError("Invalid RCA method")

        if root_cause_category not in ALLOWED_ROOT_CAUSE_CATEGORIES:
            raise ValueError("Invalid root cause category")

        self.ncr_id = ncr_id
        self.method = method
        self.problem_statement = problem_statement
        self.cause_chain = cause_chain
        self.root_cause_category = root_cause_category
        self.approved_by = approved_by
        self.approved_at = approved_at or datetime.now(timezone.utc)


class CAPA:
    def __init__(
        self,
        ncr_id,
        action_type,
        action,
        owner,
        due_date,
        capa_id=None
    ):
        # Validate fixed-value field
        if action_type not in ALLOWED_CAPA_TYPES:
            raise ValueError("Invalid CAPA type")

        self.capa_id = capa_id or str(uuid.uuid4())
        self.ncr_id = ncr_id
        self.type = action_type
        self.action = action
        self.owner = owner
        self.due_date = due_date
        self.status = "open"
        self.implemented_at = None
        self.effectiveness_check_due = None
        self.effectiveness_result = None
        self.evidence_ref = None
        self.approved_by = None
        self.approved_at = None


@dataclass(frozen=True)
class TransitionLog:
    entity: str
    entity_id: str
    from_status: str
    to_status: str
    actor: str
    at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class Notification:
    def __init__(self, ncr_id, recipient, message):
        self.notification_id = str(uuid.uuid4())
        self.ncr_id = ncr_id
        self.recipient = recipient
        self.message = message
        self.created_at = datetime.now(timezone.utc)
        self.read = False
