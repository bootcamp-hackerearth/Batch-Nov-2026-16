from decimal import Decimal
from uuid import uuid4

import pytest

from ncr.intake.ncr import raise_ncr
from ncr.models import Source, Severity, Status


def test_critical_ncr_returns_alert_instruction():
    ncr, actions = raise_ncr(
        source=Source.INCOMING,
        item_id="ITEM-001",
        lot_id=uuid4(),
        serial_no=None,
        quantity=Decimal("5"),
        description="Critical defect",
        severity=Severity.CRITICAL,
        detected_by="Inspector",
    )

    assert ncr.status == Status.OPEN
    assert any("ALERT" in action for action in actions)
    assert any("quality manager" in action.lower() for action in actions)
    assert any("within 1 minute" in action for action in actions)


def test_critical_ncr_without_lot_returns_lot_identification_action():
    ncr, actions = raise_ncr(
        source=Source.INCOMING,
        item_id="ITEM-001",
        lot_id=None,
        serial_no="SERIAL-001",
        quantity=Decimal("1"),
        description="Critical defect",
        severity=Severity.CRITICAL,
        detected_by="Inspector",
    )

    assert any("identify the lot" in action for action in actions)


def test_non_critical_ncr_does_not_return_alert():
    ncr, actions = raise_ncr(
        source=Source.INCOMING,
        item_id="ITEM-001",
        lot_id=uuid4(),
        serial_no=None,
        quantity=Decimal("2"),
        description="Minor defect",
        severity=Severity.MINOR,
        detected_by="Inspector",
    )

    assert ncr.status == Status.OPEN
    assert actions == []


def test_ncr_requires_lot_id_or_serial_number():
    with pytest.raises(ValueError, match="lot_id or serial_no is required"):
        raise_ncr(
            source=Source.INCOMING,
            item_id="ITEM-001",
            lot_id=None,
            serial_no=None,
            quantity=Decimal("1"),
            description="Missing identification",
            severity=Severity.MAJOR,
            detected_by="Inspector",
        )