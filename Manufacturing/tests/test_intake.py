
import pytest

from ncr.intake.ncr import create_ncr


def test_create_valid_ncr():
    ncr = create_ncr(
        source="incoming",
        item_id="PUMP-101",
        quantity=2,
        severity="major",
        description="Pump leakage detected",
        detected_by="Inspector-01",
        lot_id="LOT-101",
    )

    assert ncr.item_id == "PUMP-101"
    assert ncr.status == "open"
    assert ncr.severity == "major"


def test_create_ncr_without_item_id():
    with pytest.raises(ValueError, match="Item ID is required"):
        create_ncr(
            source="incoming",
            item_id="",
            quantity=2,
            severity="major",
            description="Pump leakage",
            detected_by="Inspector-01",
            lot_id="LOT-101",
        )


def test_create_ncr_without_lot_or_serial():
    with pytest.raises(ValueError, match="Either lot_id or serial_no is required"):
        create_ncr(
            source="incoming",
            item_id="PUMP-101",
            quantity=2,
            severity="major",
            description="Pump leakage",
            detected_by="Inspector-01",
        )


def test_create_ncr_with_invalid_severity():
    with pytest.raises(ValueError, match="Invalid NCR severity"):
        create_ncr(
            source="incoming",
            item_id="PUMP-101",
            quantity=2,
            severity="urgent",
            description="Pump leakage",
            detected_by="Inspector-01",
            lot_id="LOT-101",
        )


def test_create_ncr_with_zero_quantity():
    with pytest.raises(ValueError, match="Quantity must be greater than zero"):
        create_ncr(
            source="incoming",
            item_id="PUMP-101",
            quantity=0,
            severity="major",
            description="Pump leakage",
            detected_by="Inspector-01",
            lot_id="LOT-101",
        )
