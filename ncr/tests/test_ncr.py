
import pytest

from intake.ncr import (
    validate_ncr,
    notify_quality_manager,
    create_ncr
)

def valid_ncr():
    return {
        "source": "incoming",
        "item_id": "ITEM-101",
        "lot_id": "LOT-001",
        "quantity": 5,
        "description": "Defective material received",
        "severity": "major",
        "detected_by": "Om",
        "detected_at": "2026-12-06T10:30:00"
    }


def test_valid_ncr():
    assert validate_ncr(valid_ncr()) is True


def test_invalid_source():
    data = valid_ncr()
    data["source"] = "warehouse"

    with pytest.raises(ValueError):
        validate_ncr(data)


def test_invalid_severity():
    data = valid_ncr()
    data["severity"] = "urgent"

    with pytest.raises(ValueError):
        validate_ncr(data)


def test_missing_item_id():
    data = valid_ncr()
    data["item_id"] = ""

    with pytest.raises(ValueError):
        validate_ncr(data)


def test_missing_lot_and_serial_number():
    data = valid_ncr()
    data["lot_id"] = ""

    with pytest.raises(ValueError):
        validate_ncr(data)


def test_serial_number_instead_of_lot_id():
    data = valid_ncr()
    data["lot_id"] = ""
    data["serial_no"] = "SERIAL-001"

    assert validate_ncr(data) is True


def test_invalid_quantity():
    data = valid_ncr()
    data["quantity"] = 0

    with pytest.raises(ValueError):
        validate_ncr(data)


def test_missing_description():
    data = valid_ncr()
    data["description"] = ""

    with pytest.raises(ValueError):
        validate_ncr(data)

def test_missing_detected_at():
    data = valid_ncr()
    data["detected_at"] = ""

    with pytest.raises(ValueError):
        validate_ncr(data)

def test_critical_ncr_notification(capsys):
    data = valid_ncr()
    data["severity"] = "critical"

    notify_quality_manager(data)

    captured = capsys.readouterr()
    assert "critical NCR" in captured.out
    assert "Quality Manager" in captured.out


def test_minor_ncr_no_notification(capsys):
    data = valid_ncr()
    data["severity"] = "minor"

    notify_quality_manager(data)

    captured = capsys.readouterr()
    assert captured.out == ""

def test_create_valid_ncr():
    data = valid_ncr()

    result = create_ncr(data)

    assert result == data

def test_create_critical_ncr_notification(capsys):
    data = valid_ncr()
    data["severity"] = "critical"

    create_ncr(data)

    captured = capsys.readouterr()

    assert "critical NCR" in captured.out
    assert "Quality Manager" in captured.out
    assert "NCR created successfully" in captured.out
    assert data["lot_hold"] is True
    assert data["lot_hold"] is True
    assert data["notification"]["recipient"] == "Quality Manager"
    assert data["notification"]["message"] == "A critical NCR has been reported."
    assert "sent_at" in data["notification"]