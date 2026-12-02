
from datetime import datetime, timezone

from ncr.models import NCR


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
):
    """Validate NCR details and create an NCR model instance."""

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

    return NCR(
        source=source,
        item_id=item_id,
        lot_id=lot_id,
        serial_no=serial_no,
        quantity=quantity,
        severity=severity,
        description=description,
        detected_by=detected_by,
        detected_at=detected_at or datetime.now(timezone.utc),
        status="open",
        repeat_flag=False,
    )
