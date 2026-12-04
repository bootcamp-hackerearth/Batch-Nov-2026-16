from datetime import timedelta
from ncr.containment.containment import add_containment,containment_deadline,is_containment_late
from ncr.models import Severity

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