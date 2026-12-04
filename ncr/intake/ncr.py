from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional, Tuple
from uuid import UUID, uuid4
from ncr.models import NCR, Severity, Source, Status

def raise_ncr(source: Source,
              item_id: str,
              lot_id: Optional[UUID],
              serial_no: Optional[str],
              quantity: Decimal,
              description: str,
              severity: Severity,
              detected_by: str) -> Tuple[NCR, List[str]]:
    """
    Raise a non-conformance report (F-01).

    Returns the new NCR and a list of actions the caller must take (R-01).
    """
    if lot_id is None and serial_no is None:
        raise ValueError("lot_id or serial_no is required")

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
        #detected_at is set to the time the NCR object is created. A defect can be detected earlier than the moment someone enters the report.
        detected_at=datetime.now(timezone.utc),
        detected_by=detected_by,
    )

    actions: List[str] = []
    if severity == Severity.CRITICAL:
        actions.append(
            f"ALERT: Critical NCR {ncr.ncr_id}. "
            "Notify the quality manager within 1 minute (R-01)."
        )
        if lot_id is not None:
            actions.append(f"Place lot {lot_id} on hold (R-01)")
        else:
            actions.append("Lot hold needed but lot_id is missing: identify the lot")

    return ncr, actions