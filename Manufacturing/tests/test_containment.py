
import pytest
from datetime import datetime, timedelta, timezone

from ncr.intake.ncr import create_ncr
from ncr.containment import (
    get_containment_deadline,
    create_containment,
    is_containment_overdue,
    create_automatic_lot_hold,
)


def create_test_ncr(severity="major"):
    return create_ncr(
        source="incoming",
        item_id="PUMP-401",
        quantity=2,
        severity=severity,
        description="Containment test",
        detected_by="Inspector-01",
        lot_id="LOT-401",
    )


def test_critical_containment_deadline():
    ncr = create_test_ncr("critical")

    deadline = get_containment_deadline(ncr)

    assert deadline == ncr.detected_at + timedelta(hours=24)


def test_major_containment_deadline():
    ncr = create_test_ncr("major")

    deadline = get_containment_deadline(ncr)

    assert deadline == ncr.detected_at + timedelta(hours=72)


def test_minor_containment_deadline():
    ncr = create_test_ncr("minor")

    deadline = get_containment_deadline(ncr)

    assert deadline == ncr.detected_at + timedelta(hours=72)


def test_invalid_severity_deadline():
    ncr = create_test_ncr()
    ncr.severity = "invalid"

    with pytest.raises(ValueError, match="Invalid NCR severity"):
        get_containment_deadline(ncr)


def test_create_valid_containment():
    ncr = create_test_ncr()

    containment = create_containment(
        ncr,
        "Inspect affected items",
        "Engineer-01",
    )

    assert containment.ncr_id == ncr.ncr_id
    assert containment.action == "Inspect affected items"
    assert containment.owner == "Engineer-01"
    assert containment.lot_hold is False


def test_critical_containment_has_lot_hold():
    ncr = create_test_ncr("critical")

    containment = create_containment(
        ncr,
        "Isolate affected lot",
        "Engineer-01",
    )

    assert containment.lot_hold is True


def test_missing_containment_action():
    ncr = create_test_ncr()

    with pytest.raises(ValueError, match="Containment action is required"):
        create_containment(ncr, "", "Engineer-01")


def test_missing_containment_owner():
    ncr = create_test_ncr()

    with pytest.raises(ValueError, match="Containment owner is required"):
        create_containment(ncr, "Inspect items", "")


def test_critical_automatic_lot_hold():
    ncr = create_test_ncr("critical")

    hold = create_automatic_lot_hold(ncr)

    assert hold is not None
    assert hold.ncr_id == ncr.ncr_id
    assert hold.lot_hold is True


def test_major_has_no_automatic_lot_hold():
    ncr = create_test_ncr("major")

    hold = create_automatic_lot_hold(ncr)

    assert hold is None


def test_containment_completed_on_time():
    ncr = create_test_ncr()
    deadline = get_containment_deadline(ncr)

    containment = create_containment(
        ncr,
        "Inspect affected items",
        "Engineer-01",
        done_at=deadline,
    )

    assert is_containment_overdue(ncr, containment) is False


def test_containment_completed_late():
    ncr = create_test_ncr()
    deadline = get_containment_deadline(ncr)

    containment = create_containment(
        ncr,
        "Inspect affected items",
        "Engineer-01",
        done_at=deadline + timedelta(hours=1),
    )

    assert is_containment_overdue(ncr, containment) is True


def test_pending_containment_overdue():
    ncr = create_test_ncr()
    deadline = get_containment_deadline(ncr)

    containment = create_containment(
        ncr,
        "Inspect affected items",
        "Engineer-01",
    )

    reference_time = deadline + timedelta(hours=1)

    assert is_containment_overdue(
        ncr, containment, reference_time
    ) is True


def test_pending_containment_not_overdue():
    ncr = create_test_ncr()
    deadline = get_containment_deadline(ncr)

    containment = create_containment(
        ncr,
        "Inspect affected items",
        "Engineer-01",
    )

    reference_time = deadline - timedelta(hours=1)

    assert is_containment_overdue(
        ncr, containment, reference_time
    ) is False
