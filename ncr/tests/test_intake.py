from decimal import Decimal
from uuid import uuid4
import pytest
from ncr.intake.ncr import raise_ncr
from ncr.models import Source, Severity, Status
from ncr.exceptions import DomainError

def test_critical_ncr_returns_notification_with_alert():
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
    assert len(actions) == 1
    assert "NCR CREATED SUCCESSFULLY" in actions[0]
    assert str(ncr.ncr_id) in actions[0]
    assert "Severity: Critical" in actions[0]
    assert "Status: Open" in actions[0]
    assert "Notify the Quality Manager within 1 minute" in actions[0]
    assert "Initiate containment immediately" in actions[0]
    assert "Place the affected lot on hold" in actions[0]

def test_critical_ncr_without_lot_returns_notification():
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

    assert len(actions) == 1
    assert "NCR CREATED SUCCESSFULLY" in actions[0]
    assert "Initiate containment immediately" in actions[0]
    assert "Place the affected lot on hold" in actions[0]

def test_non_critical_ncr_returns_creation_confirmation():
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
    assert len(actions) == 1
    assert "NCR CREATED SUCCESSFULLY" in actions[0]
    assert str(ncr.ncr_id) in actions[0]
    assert "Severity: Minor" in actions[0]
    assert "Status: Open" in actions[0]
    assert "Immediate action required" not in actions[0]

def test_ncr_requires_lot_id_or_serial_number():
    with pytest.raises(
        DomainError,
        match="Either lot_id or serial_no is required.",
    ):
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

def test_ncr_rejects_empty_item_id():
    with pytest.raises(DomainError, match="Item ID cannot be empty."):
        raise_ncr(
            source=Source.INCOMING,
            item_id="   ",
            lot_id=uuid4(),
            serial_no=None,
            quantity=Decimal("1"),
            description="Defect found",
            severity=Severity.MINOR,
            detected_by="Inspector",
        )

def test_ncr_rejects_empty_description():
    with pytest.raises(DomainError, match="Description cannot be empty."):
        raise_ncr(
            source=Source.INCOMING,
            item_id="ITEM-001",
            lot_id=uuid4(),
            serial_no=None,
            quantity=Decimal("1"),
            description=" ",
            severity=Severity.MINOR,
            detected_by="Inspector",
        )

def test_ncr_rejects_empty_detected_by():
    with pytest.raises(DomainError, match="Detected by cannot be empty."):
        raise_ncr(
            source=Source.INCOMING,
            item_id="ITEM-001",
            lot_id=uuid4(),
            serial_no=None,
            quantity=Decimal("1"),
            description="Defect found",
            severity=Severity.MINOR,
            detected_by="",
        )

def test_ncr_rejects_zero_quantity():
    with pytest.raises(
        DomainError,
        match="Quantity must be greater than zero.",
    ):
        raise_ncr(
            source=Source.INCOMING,
            item_id="ITEM-001",
            lot_id=uuid4(),
            serial_no=None,
            quantity=Decimal("0"),
            description="Defect found",
            severity=Severity.MINOR,
            detected_by="Inspector",
        )

def test_ncr_rejects_invalid_source():
    with pytest.raises(DomainError, match="Invalid NCR source."):
        raise_ncr(
            source="warehouse",
            item_id="ITEM-001",
            lot_id=uuid4(),
            serial_no=None,
            quantity=Decimal("1"),
            description="Defect found",
            severity=Severity.MINOR,
            detected_by="Inspector",
        )

def test_ncr_rejects_invalid_severity():
    with pytest.raises(DomainError, match="Invalid NCR severity."):
        raise_ncr(
            source=Source.INCOMING,
            item_id="ITEM-001",
            lot_id=uuid4(),
            serial_no=None,
            quantity=Decimal("1"),
            description="Defect found",
            severity="urgent",
            detected_by="Inspector",
        )