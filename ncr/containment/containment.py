from datetime import datetime, timedelta, timezone
from typing import Optional, List, Tuple
from ncr.models import NCR, Containment, Severity
from ncr.config import CRITICAL_CONTAINMENT_HOURS,MAJOR_CONTAINMENT_HOURS
from ncr.containment.hold import check_lot_hold
from ncr.exceptions import DomainError

def containment_deadline(ncr: NCR) -> datetime:
    """Calculate the containment deadline based on NCR severity."""

    if ncr.severity == Severity.CRITICAL:
        hours = CRITICAL_CONTAINMENT_HOURS
    elif ncr.severity in (Severity.MAJOR, Severity.MINOR):
        hours = MAJOR_CONTAINMENT_HOURS
    else:
        raise DomainError("Invalid NCR severity.")

    return ncr.detected_at + timedelta(hours=hours)

def add_containment(
    ncr: NCR,
    action: str,
    owner: str,
    done_at: Optional[datetime] = None,
    lot_hold: bool = False,
) -> Containment:
    """Create the containment action for an NCR (F-02)."""

    if not action.strip():
        raise DomainError("Containment action cannot be empty.")

    if not owner.strip():
        raise DomainError("Containment owner cannot be empty.")

    if done_at is not None:
        if done_at.tzinfo is None or done_at.utcoffset() is None:
            raise DomainError("done_at must be timezone-aware.")

        if done_at < ncr.detected_at:
            raise DomainError(
                "Containment cannot be completed before NCR detection."
            )

    lot_hold = check_lot_hold(ncr) or lot_hold

    return Containment(
        ncr_id=ncr.ncr_id,
        action=action,
        owner=owner,
        done_at=done_at,
        lot_hold=lot_hold,
    )

def is_containment_late(ncr: NCR, containment: Containment) -> bool:
    """Check whether containment is late or overdue."""

    deadline = containment_deadline(ncr)

    if containment.done_at is not None:
        return containment.done_at > deadline

    return datetime.now(timezone.utc) > deadline


def generate_containment_reminder(ncr: NCR,containment: Containment,now: Optional[datetime] = None) -> str:
    """Generate a reminder for pending containment."""

    if containment.done_at is not None:
        return ""

    current_time = now or datetime.now(timezone.utc)

    if current_time.tzinfo is None or current_time.utcoffset() is None:
        raise DomainError("Reminder check time must be timezone-aware.")

    deadline = containment_deadline(ncr)

    if current_time > deadline:
        reminder_status = "OVERDUE"
    else:
        reminder_status = "PENDING"

    return (
        f"CONTAINMENT {reminder_status}\n"
        f"NCR ID: {ncr.ncr_id}\n"
        f"Owner: {containment.owner}\n"
        f"Deadline: {deadline.isoformat()}\n"
        "Action required: Complete the containment activity."
    )

def generate_overdue_containment_report(
    ncrs: List[NCR],
    containments: List[Containment],
    now: Optional[datetime] = None,
) -> List[Tuple[NCR, Optional[Containment], datetime]]:
    """
    Generate a report of NCRs with overdue pending containment.

    Includes NCRs without a containment record if their deadline
    has passed.

    Returns tuples containing the NCR, its containment record
    (if available), and its deadline.
    """

    current_time = now or datetime.now(timezone.utc)

    if current_time.tzinfo is None or current_time.utcoffset() is None:
        raise DomainError("Report check time must be timezone-aware.")

    containment_by_ncr = {
        containment.ncr_id: containment
        for containment in containments
    }

    overdue_records = []

    for ncr in ncrs:
        containment = containment_by_ncr.get(ncr.ncr_id)
        deadline = containment_deadline(ncr)

        if containment is not None and containment.done_at is not None:
            continue

        if current_time > deadline:
            overdue_records.append(
                (ncr, containment, deadline)
            )

    return overdue_records