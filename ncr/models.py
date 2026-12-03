from dataclasses import dataclass
from datetime import datetime,date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID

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

@dataclass
class Containment:
    ncr_id: UUID
    action: str
    owner: str
    done_at: Optional[datetime]
    lot_hold: bool