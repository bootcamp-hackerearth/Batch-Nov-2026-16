from decimal import Decimal
from uuid import uuid4
import pytest
from ncr.exceptions import DomainError
from ncr.intake.ncr import containment_alerts, raise_ncr
from ncr.models import Role, Source, Severity, Status

def test_critical_ncr_returns_notification_with_alert():
    """Raise a critical NCR for a known lot and capture the notification.
    The report stays open and the callback receives the same alert shown in the Quality
    Manager's queue.
    """
    delivered = []
    ncr, actions = raise_ncr(
        source=Source.INCOMING,
        item_id="ITEM-001",
        lot_id=uuid4(),
        serial_no=None,
        quantity=Decimal("5"),
        description="Critical defect",
        severity=Severity.CRITICAL,
        detected_by="Inspector",
        notify=lambda role, message: delivered.append((role, message)),
    )

    assert delivered == [(Role.QUALITY_MANAGER, actions[0])]
    assert ncr.status == Status.OPEN
    assert len(actions) == 1
    assert "NCR CREATED SUCCESSFULLY" in actions[0]
    assert str(ncr.ncr_id) in actions[0]
    assert "Severity: Critical" in actions[0]
    assert "Status: Open" in actions[0]
    alert, = containment_alerts([ncr], Role.QUALITY_MANAGER)
    assert alert.startswith("CRITICAL NCR AWAITING CONTAINMENT\n")
    assert alert.split("\n", 1)[1] == actions[0].split("\n", 1)[1]
    assert containment_alerts([ncr], Role.PRODUCTION_ENGINEER) == []
    assert "To: Quality Manager" in actions[0]
    assert "Initiate containment immediately" in actions[0]
    assert "record the hold during containment" in actions[0]

def test_critical_ncr_without_lot_returns_notification():
    """Raise a critical report using only a serial number.
    The alert still asks for immediate containment and tells the handler to record the hold.
    """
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
    assert "record the hold during containment" in actions[0]

def test_non_critical_ncr_returns_creation_confirmation():
    """Raise a minor NCR and check its confirmation.
    The report stays open and the message omits the urgent containment instructions.
    """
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
    """Try to raise an NCR without a lot ID or serial number.
    Intake must reject a report with neither way to identify the affected material.
    """
    with pytest.raises(
        DomainError,
        match="Either lot ID or serial number must be provided.",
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
    """Try to raise an NCR with a blank item ID.
    The item identifier is required even when a lot is supplied.
    """
    with pytest.raises(
        DomainError,
        match="Item ID cannot be empty.",
    ):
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
    """Try to raise an NCR with a blank description.
    The report must say what the defect is.
    """
    with pytest.raises(
        DomainError,
        match="Description cannot be empty.",
    ):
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
    """Try to raise an NCR with no reporter name.
    The record must identify who detected the issue.
    """
    with pytest.raises(
        DomainError,
        match="Detected by cannot be empty.",
    ):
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
    """Try to report an affected quantity of zero.
    Intake requires a positive quantity.
        .
    """
    with pytest.raises(
        DomainError,
        match="Quantity must be a positive number.",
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
    """Try to raise an NCR with a source outside the supported values.
    Intake must reject the unknown source.
    """
    with pytest.raises(
        DomainError,
        match="Invalid NCR source.",
    ):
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
    """Try to raise an NCR with a severity outside the supported values.
    Intake must reject the unknown severity.
    """
    with pytest.raises(
        DomainError,
        match="Invalid NCR severity.",
    ):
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
