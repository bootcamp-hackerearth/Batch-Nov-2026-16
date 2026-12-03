
from datetime import datetime, timedelta, timezone

from config import (
    CRITICAL_CONTAINMENT_HOURS,
    MAJOR_CONTAINMENT_HOURS,
)
from ncr.models import Containment


def get_containment_deadline(ncr):
    """Calculate the containment deadline based on NCR severity."""

    if ncr.severity == "critical":
        hours = CRITICAL_CONTAINMENT_HOURS
    elif ncr.severity in ("major", "minor"):
        hours = MAJOR_CONTAINMENT_HOURS
    else:
        raise ValueError(f"Invalid NCR severity: {ncr.severity}")

    return ncr.detected_at + timedelta(hours=hours)


def create_containment(ncr, action, owner, done_at=None):
    """Create a containment record for an NCR."""

    if not action or not action.strip():
        raise ValueError("Containment action is required")

    if not owner or not owner.strip():
        raise ValueError("Containment owner is required")

    # Critical NCRs must automatically place the lot on hold.
    lot_hold = ncr.severity == "critical"

    return Containment(
        ncr_id=ncr.ncr_id,
        action=action,
        owner=owner,
        done_at=done_at,
        lot_hold=lot_hold,
    )


def is_containment_overdue(ncr, containment, reference_time=None):
    """Check whether containment has passed its deadline."""

    reference_time = reference_time or datetime.now(timezone.utc)
    deadline = get_containment_deadline(ncr)

    if containment.done_at is not None:
        return containment.done_at > deadline

    return reference_time > deadline


def create_automatic_lot_hold(ncr):
    """Apply an automatic lot hold when a critical NCR is created."""

    if ncr.severity != "critical":
        return None

    return Containment(
        ncr_id=ncr.ncr_id,
        action="Automatic lot hold applied for critical NCR",
        owner="System",
        done_at=None,
        lot_hold=True,
    )

