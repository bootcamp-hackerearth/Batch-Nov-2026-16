from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple
from ncr.models import NCR, Containment, Severity, Status
from ncr.config import CRITICAL_CONTAINMENT_HOURS, MAJOR_CONTAINMENT_HOURS
from ncr.containment.hold import check_lot_hold
from ncr.exceptions import DomainError, ValidationError

def containment_deadline(ncr: NCR) -> datetime:
    """Calculate when containment is due from the time the defect was detected.
    Critical NCRs get 24 hours and major or minor NCRs get 72 hours.
    """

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
    """Create a containment record for an open NCR.
    A critical report with a known lot gets a hold flag, and completing any critical containment
    requires a hold.
    Completion must fall between detection and the current time.
    """

    if ncr.status != Status.OPEN:
        raise DomainError("Containment can only be recorded while the NCR is open.")
    if not isinstance(lot_hold, bool):
        raise ValidationError("Lot hold must be a boolean.")
    lot_hold = check_lot_hold(ncr) or lot_hold
    if ncr.severity == Severity.CRITICAL and done_at is not None and not lot_hold:
        raise ValidationError("Confirm the affected material is held before completing containment.")

    containment = Containment(
        ncr_id=ncr.ncr_id,
        action=action,
        owner=owner,
        done_at=done_at,
        lot_hold=lot_hold,
    )

    if containment.done_at is not None:
        if containment.done_at < ncr.detected_at:
            raise DomainError("Containment cannot be completed before NCR detection.")
        if containment.done_at > datetime.now(timezone.utc):
            raise ValidationError("Containment cannot be completed in the future.")

    return containment

def is_containment_late(
    ncr: NCR,
    containment: Containment,
) -> bool:
    """Compare containment with the NCR deadline.
    Use the completion time if the work is done, or the current time if it is still pending.
    """

    deadline = containment_deadline(ncr)

    if containment.done_at is not None:
        return containment.done_at > deadline

    return datetime.now(timezone.utc) > deadline

def generate_containment_reminder(
    ncr: NCR,
    containment: Containment,
    now: Optional[datetime] = None,
) -> str:
    """Build a reminder for pending containment and label it overdue once the deadline passes.
    A completed action returns an empty message.
    """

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
    """Find NCRs whose containment deadline has passed and whose containment is unfinished or
    missing.
    Each result includes the NCR, its containment record if available, and its deadline.
    """

    current_time = now or datetime.now(timezone.utc)

    if current_time.tzinfo is None or current_time.utcoffset() is None:
        raise DomainError("Report check time must be timezone-aware.")

    containment_by_ncr = {
        containment.ncr_id: containment
        for containment in containments
    }

    overdue_records: List[
        Tuple[NCR, Optional[Containment], datetime]
        ] = []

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