from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional, Tuple
from uuid import UUID, uuid4
from ncr.models import NCR, Severity, Source, Status
from ncr.exceptions import DomainError

def generate_ncr_notification(ncr: NCR) -> str:
    """Generate an interface notification after NCR creation."""

    notification = (
        "NCR CREATED SUCCESSFULLY\n"
        f"NCR ID: {ncr.ncr_id}\n"
        f"Severity: {ncr.severity.value.title()}\n"
        f"Status: {ncr.status.value.title()}"
    )

    if ncr.severity == Severity.CRITICAL:
        notification += (
            "\n\nImmediate action required:\n"
            "- Notify the Quality Manager within 1 minute.\n"
            "- Initiate containment immediately.\n"
            "- Place the affected lot on hold."
        )

    return notification

def raise_ncr(
    source: Source,
    item_id: str,
    lot_id: Optional[UUID],
    serial_no: Optional[str],
    quantity: Decimal,
    description: str,
    severity: Severity,
    detected_by: str,
) -> Tuple[NCR, List[str]]:
    """
    Raise a non-conformance report (F-01).

    Returns the new NCR and a list of notifications.
    """

    if lot_id is None and serial_no is None:
        raise DomainError("Either lot_id or serial_no is required.")

    if not item_id.strip():
        raise DomainError("Item ID cannot be empty.")

    if not description.strip():
        raise DomainError("Description cannot be empty.")

    if not detected_by.strip():
        raise DomainError("Detected by cannot be empty.")

    if quantity <= 0:
        raise DomainError("Quantity must be greater than zero.")

    if not isinstance(source, Source):
        raise DomainError("Invalid NCR source.")

    if not isinstance(severity, Severity):
        raise DomainError("Invalid NCR severity.")

    ncr = NCR(
        ncr_id=uuid4(),
        source=source,
        item_id=item_id,
        lot_id=lot_id,
        serial_no=serial_no,
        quantity=quantity,
        severity=severity,
        description=description,
        status=Status.OPEN,
        repeat_flag=False,
        detected_at=datetime.now(timezone.utc),
        detected_by=detected_by,
    )

    actions: List[str] = []

    notification = generate_ncr_notification(ncr)

    if notification:
        actions.append(notification)

    return ncr, actions