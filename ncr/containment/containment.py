from datetime import datetime, timedelta, timezone
from typing import Optional
from ncr.models import NCR, Containment, Severity
from ncr.config import CRITICAL_CONTAINMENT_HOURS, MAJOR_CONTAINMENT_HOURS
from ncr.containment.hold import check_lot_hold

def containment_deadline(ncr: NCR) -> datetime:
    """
    Calculate the containment deadline based on NCR severity.
    """

    if ncr.severity == Severity.CRITICAL:
        hours = CRITICAL_CONTAINMENT_HOURS
    else:
        hours = MAJOR_CONTAINMENT_HOURS

    return ncr.detected_at + timedelta(hours=hours)

def add_containment(
    ncr: NCR,
    action: str,
    owner: str,
    done_at: Optional[datetime] = None,
    lot_hold: bool = False,
) -> Containment:
    """
    Create the containment action for an NCR (F-02)
    """
    if not action.strip():
        raise ValueError("Containment action cannot be empty")

    if not owner.strip():
        raise ValueError("Containment owner cannot be empty")

    if done_at is not None:
        if done_at.tzinfo is None or done_at.utcoffset() is None:
            raise ValueError("done_at must be timezone-aware")

        if done_at < ncr.detected_at:
            raise ValueError("Containment cannot be completed before NCR detection")

        # if done_at > deadline:
        #     raise ValueError("Containment deadline exceeded")

    lot_hold = check_lot_hold(ncr) or lot_hold #if severity is critical, the lot is for hold and it should be contained

    return Containment(
        ncr_id=ncr.ncr_id,
        action=action,
        owner=owner,
        done_at=done_at,
        lot_hold=lot_hold,
    )

def is_containment_late(ncr: NCR, containment: Containment) -> bool:
    """
    Check whether containment is completed late or is overdue.
    R-02 says late containment is flagged on the report. For now this only answers yes or no for one NCR. 
    Later, a report function will go through all NCRs and list the late ones, like the systemic review list.
    """

    deadline = containment_deadline(ncr)

    if containment.done_at is not None:
        return containment.done_at > deadline

    return datetime.now(timezone.utc) > deadline