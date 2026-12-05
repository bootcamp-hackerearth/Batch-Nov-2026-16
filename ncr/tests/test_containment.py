
import pytest

from containment.containment import (
    validate_containment,
    validate_containment_deadline,
    create_containment
)

def valid_containment():
    return {
        "action_text": "Move defective items to quarantine",
        "owner": "Om",
        "done_at": "2026-12-06T10:00:00",
        "lot_hold": True
    }


def test_valid_containment():
    assert validate_containment(valid_containment()) is True


def test_missing_action_text():
    data = valid_containment()
    data["action_text"] = ""

    with pytest.raises(ValueError):
        validate_containment(data)


def test_missing_owner():
    data = valid_containment()
    data["owner"] = ""

    with pytest.raises(ValueError):
        validate_containment(data)


def test_missing_done_at():
    data = valid_containment()
    data["done_at"] = ""

    with pytest.raises(ValueError):
        validate_containment(data)


def test_invalid_lot_hold():
    data = valid_containment()
    data["lot_hold"] = "yes"

    with pytest.raises(ValueError):
        validate_containment(data)


def test_critical_containment_within_24_hours():
    assert validate_containment_deadline(
        "critical",
        "2026-12-06T10:00:00",
        "2026-12-07T09:00:00"
    ) is True


def test_critical_containment_after_24_hours():
    with pytest.raises(ValueError):
        validate_containment_deadline(
            "critical",
            "2026-12-06T10:00:00",
            "2026-12-07T11:00:00"
        )


def test_major_containment_within_72_hours():
    assert validate_containment_deadline(
        "major",
        "2026-12-06T10:00:00",
        "2026-12-09T09:00:00"
    ) is True


def test_minor_containment_after_72_hours():
    with pytest.raises(ValueError):
        validate_containment_deadline(
            "minor",
            "2026-12-06T10:00:00",
            "2026-12-09T11:00:00"
        )
def test_create_containment():
    data = valid_containment()

    result = create_containment(
        data,
        "critical",
        "2026-12-06T10:00:00"
    )

    assert result == data


def test_create_containment_with_exceeded_deadline():
    data = valid_containment()
    data["done_at"] = "2026-12-07T11:00:00"

    with pytest.raises(ValueError):
        create_containment(
            data,
            "critical",
            "2026-12-06T10:00:00"
        )


def test_containment_before_ncr_detection():
    with pytest.raises(ValueError):
        validate_containment_deadline(
            "critical",
            "2026-12-06T10:00:00",
            "2026-12-06T09:00:00"
        )        