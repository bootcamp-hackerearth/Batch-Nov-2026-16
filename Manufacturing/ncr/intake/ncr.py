
from ncr.models import NCR
from ncr.notifications import notify_quality_manager
from ncr.containment import create_automatic_lot_hold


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

# Stores automatic lot-hold containment records.
AUTOMATIC_HOLDS = []


def create_ncr(
    *,
    source,
    item_id,
    quantity,
    severity,
    description,
    detected_by,
    lot_id=None,
    serial_no=None,
    detected_at=None,
    notifications=None,
):
    """Validate NCR details, create NCR, notify and apply critical lot hold."""

    if source not in ALLOWED_SOURCES:
        raise ValueError(f"Invalid NCR source: {source}")

    if severity not in ALLOWED_SEVERITIES:
        raise ValueError(f"Invalid NCR severity: {severity}")

    if not item_id or not item_id.strip():
        raise ValueError("Item ID is required")

    if not lot_id and not serial_no:
        raise ValueError("Either lot_id or serial_no is required")

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    if not description or not description.strip():
        raise ValueError("Description is required")

    if not detected_by or not detected_by.strip():
        raise ValueError("Detected by is required")

    ncr = NCR(
        source=source,
        item_id=item_id,
        lot_id=lot_id,
        serial_no=serial_no,
        quantity=quantity,
        severity=severity,
        description=description,
        detected_by=detected_by,
    )

    if detected_at is not None:
        ncr.detected_at = detected_at

    # Notify the Quality Manager for critical NCRs.
    notify_quality_manager(ncr, notifications)

    # Automatically place critical NCR lots on hold.
    automatic_hold = create_automatic_lot_hold(ncr)

    if automatic_hold is not None:
        AUTOMATIC_HOLDS.append(automatic_hold)

    return ncr
