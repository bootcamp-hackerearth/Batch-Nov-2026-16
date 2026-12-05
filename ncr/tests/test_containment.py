from datetime import timedelta, datetime, timezone
from ncr.containment.containment import add_containment,containment_deadline,is_containment_late
from ncr.models import Severity
from dataclasses import replace
import pytest

def test_critical_ncr_automatically_places_lot_on_hold(sample_ncr):
    sample_ncr.severity = Severity.CRITICAL

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
    )

    assert containment.lot_hold is True

def test_non_critical_ncr_does_not_automatically_place_lot_on_hold(sample_ncr):
    sample_ncr.severity = Severity.MAJOR

    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
    )

    assert containment.lot_hold is False

def test_major_containment_deadline(sample_ncr):
    sample_ncr.severity = Severity.MAJOR

    deadline = containment_deadline(sample_ncr)

    assert deadline == sample_ncr.detected_at + timedelta(hours=72)

def test_critical_containment_deadline(sample_ncr):
    sample_ncr.severity = Severity.CRITICAL

    deadline = containment_deadline(sample_ncr)

    assert deadline == sample_ncr.detected_at + timedelta(hours=24)

def test_completed_late_containment_is_flagged(sample_ncr):
    deadline = containment_deadline(sample_ncr)

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
        done_at=deadline + timedelta(minutes=1),
    )

    assert is_containment_late(sample_ncr, containment) is True

def test_completed_on_time_containment_is_not_flagged(sample_ncr):
    deadline = containment_deadline(sample_ncr)

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
        done_at=deadline,
    )

    assert is_containment_late(sample_ncr, containment) is False

def test_add_containment_rejects_empty_action(sample_ncr):
    with pytest.raises(ValueError):
        add_containment(
            ncr=sample_ncr,
            action=" ",
            owner="Quality Engineer",
        )

def test_add_containment_rejects_empty_owner(sample_ncr):
    with pytest.raises(ValueError):
        add_containment(
            ncr=sample_ncr,
            action="Isolate affected material",
            owner=" ",
        )

def test_add_containment_rejects_naive_done_at(sample_ncr):
    with pytest.raises(ValueError):
        add_containment(
            ncr=sample_ncr,
            action="Isolate affected material",
            owner="Quality Engineer",
            done_at=datetime.now(),
        )

def test_add_containment_rejects_done_at_before_detection(sample_ncr):
    earlier_time = sample_ncr.detected_at - timedelta(minutes=1)

    with pytest.raises(ValueError):
        add_containment(
            ncr=sample_ncr,
            action="Isolate affected material",
            owner="Quality Engineer",
            done_at=earlier_time,
        )

def test_pending_containment_is_late_when_deadline_passed(sample_ncr):
    old_ncr = replace(
        sample_ncr,
        detected_at=datetime.now(timezone.utc) - timedelta(hours=100),
    )

    containment = add_containment(
        ncr=old_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
    )

    assert is_containment_late(old_ncr, containment) is True