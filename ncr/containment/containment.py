from datetime import datetime, timedelta
from typing import Optional
from ncr.models import NCR, Containment, Severity
from ncr.config import CRITICAL_CONTAINMENT_HOURS, MAJOR_CONTAINMENT_HOURS
from ncr.containment.hold import check_lot_hold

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

    if ncr.severity == Severity.CRITICAL:
        deadline_hours = CRITICAL_CONTAINMENT_HOURS
    else:
        deadline_hours = MAJOR_CONTAINMENT_HOURS

    deadline = ncr.detected_at + timedelta(hours=deadline_hours)

    if done_at is not None:
        if done_at.tzinfo is None or done_at.utcoffset() is None:
            raise ValueError("done_at must be timezone-aware")

        if done_at < ncr.detected_at:
            raise ValueError("Containment cannot be completed before NCR detection")

        if done_at > deadline:
            raise ValueError("Containment deadline exceeded")

    lot_hold = check_lot_hold(ncr) or lot_hold #if severity is critical, the lot is for hold and it should be contained

    return Containment(
        ncr_id=ncr.ncr_id,
        action=action,
        owner=owner,
        done_at=done_at,
        lot_hold=lot_hold,
    )