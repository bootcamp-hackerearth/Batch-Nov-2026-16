from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from ncr.models import NCR, Role, Severity, Source, Status

def generate_ncr_notification(ncr: NCR, heading: str = "NCR CREATED SUCCESSFULLY") -> str:
    """Describe an NCR using the heading supplied by the caller.
    A critical report includes the affected lot or serial number and asks the Quality Manager to
    start containment.
    """

    notification = (
        f"{heading}\n"
        f"NCR ID: {ncr.ncr_id}\n"
        f"Severity: {ncr.severity.value.title()}\n"
        f"Status: {ncr.status.value.title()}"
    )

    if ncr.severity == Severity.CRITICAL:
        reference = f"Lot {ncr.lot_id}" if ncr.lot_id else f"Serial {ncr.serial_no}"
        notification += (
            "\n\nImmediate action required:\n"
            f"To: Quality Manager — {reference} ({ncr.item_id})\n"
            f"Defect: {ncr.description} (quantity {ncr.quantity})\n"
            "- Initiate containment immediately.\n"
            "- Identify the affected material and record the hold during containment."
        )

    return notification

def containment_alerts(ncrs: list[NCR], recipient: Role) -> list[str]:
    """List open critical NCRs that still need containment.
    Only the Quality Manager role receives this list.
    """
    if recipient != Role.QUALITY_MANAGER:
        return []
    return [
        generate_ncr_notification(ncr, "CRITICAL NCR AWAITING CONTAINMENT")
        for ncr in ncrs
        if ncr.severity == Severity.CRITICAL and ncr.status == Status.OPEN
    ]

def raise_ncr(
    source: Source,
    item_id: str,
    lot_id: UUID | None,
    serial_no: str | None,
    quantity: Decimal,
    description: str,
    severity: Severity,
    detected_by: str,
    notify=None,
) -> tuple[NCR, list[str]]:
    """Create an open NCR and return it with its confirmation message.
    A critical report also calls notify(role, message) when a notification function is supplied.
    """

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

    notification = generate_ncr_notification(ncr)
    if ncr.severity == Severity.CRITICAL and notify is not None:
        notify(Role.QUALITY_MANAGER, notification)
    return ncr, [notification]
