from datetime import datetime, timedelta, timezone
from dataclasses import replace
import pytest
from ncr.containment.containment import add_containment,containment_deadline,is_containment_late,generate_containment_reminder,generate_overdue_containment_report
from ncr.models import Severity
from ncr.exceptions import DomainError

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

def test_existing_lot_hold_is_preserved(sample_ncr):
    sample_ncr.severity = Severity.MAJOR

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
        lot_hold=True,
    )

    assert containment.lot_hold is True

def test_major_containment_deadline(sample_ncr):
    sample_ncr.severity = Severity.MAJOR

    deadline = containment_deadline(sample_ncr)

    assert deadline == sample_ncr.detected_at + timedelta(hours=72)

def test_minor_containment_deadline(sample_ncr):
    sample_ncr.severity = Severity.MINOR

    deadline = containment_deadline(sample_ncr)

    assert deadline == sample_ncr.detected_at + timedelta(hours=72)

def test_critical_containment_deadline(sample_ncr):
    sample_ncr.severity = Severity.CRITICAL

    deadline = containment_deadline(sample_ncr)

    assert deadline == sample_ncr.detected_at + timedelta(hours=24)

def test_containment_deadline_rejects_invalid_severity(sample_ncr):
    sample_ncr.severity = "urgent"

    with pytest.raises(DomainError, match="Invalid NCR severity."):
        containment_deadline(sample_ncr)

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
    with pytest.raises(
        DomainError,
        match="Containment action cannot be empty.",
    ):
        add_containment(
            ncr=sample_ncr,
            action=" ",
            owner="Quality Engineer",
        )

def test_add_containment_rejects_empty_owner(sample_ncr):
    with pytest.raises(
        DomainError,
        match="Containment owner cannot be empty.",
    ):
        add_containment(
            ncr=sample_ncr,
            action="Isolate affected material",
            owner=" ",
        )

def test_add_containment_rejects_naive_done_at(sample_ncr):
    with pytest.raises(
        DomainError,
        match="done_at must be timezone-aware.",
    ):
        add_containment(
            ncr=sample_ncr,
            action="Isolate affected material",
            owner="Quality Engineer",
            done_at=datetime.now(),
        )

def test_add_containment_rejects_done_at_before_detection(sample_ncr):
    earlier_time = sample_ncr.detected_at - timedelta(minutes=1)

    with pytest.raises(
        DomainError,
        match="Containment cannot be completed before NCR detection.",
    ):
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

def test_pending_containment_is_not_late_before_deadline(sample_ncr):
    recent_ncr = replace(
        sample_ncr,
        detected_at=datetime.now(timezone.utc) - timedelta(hours=1),
    )

    containment = add_containment(
        ncr=recent_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
    )

    assert is_containment_late(recent_ncr, containment) is False


def test_pending_containment_generates_reminder(sample_ncr):
    sample_ncr.severity = Severity.MAJOR

    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
    )

    now = sample_ncr.detected_at + timedelta(hours=1)

    reminder = generate_containment_reminder(
        sample_ncr,
        containment,
        now=now,
    )

    assert "CONTAINMENT PENDING" in reminder
    assert str(sample_ncr.ncr_id) in reminder
    assert "Quality Engineer" in reminder
    assert "Action required" in reminder


def test_overdue_containment_generates_reminder(sample_ncr):
    sample_ncr.severity = Severity.MAJOR

    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
    )

    now = containment_deadline(sample_ncr) + timedelta(hours=1)

    reminder = generate_containment_reminder(
        sample_ncr,
        containment,
        now=now,
    )

    assert "CONTAINMENT OVERDUE" in reminder
    assert "Quality Engineer" in reminder


def test_completed_containment_does_not_generate_reminder(sample_ncr):
    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
        done_at=sample_ncr.detected_at + timedelta(hours=1),
    )

    reminder = generate_containment_reminder(
        sample_ncr,
        containment,
    )

    assert reminder == ""


def test_reminder_rejects_naive_check_time(sample_ncr):
    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
    )

    with pytest.raises(
        DomainError,
        match="Reminder check time must be timezone-aware.",
    ):
        generate_containment_reminder(
            sample_ncr,
            containment,
            now=datetime.now(),
        )


def test_report_includes_pending_overdue_containment(sample_ncr):
    sample_ncr.severity = Severity.MAJOR

    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
    )

    now = containment_deadline(sample_ncr) + timedelta(hours=1)

    report = generate_overdue_containment_report(
        [sample_ncr], [containment], now=now
    )

    assert len(report) == 1
    assert report[0][0] == sample_ncr
    assert report[0][1] == containment


def test_report_includes_ncr_without_containment_record(sample_ncr):
    sample_ncr.severity = Severity.CRITICAL
    now = containment_deadline(sample_ncr) + timedelta(hours=1)

    report = generate_overdue_containment_report(
        [sample_ncr], [], now=now
    )

    assert len(report) == 1
    assert report[0][0] == sample_ncr
    assert report[0][1] is None


def test_report_excludes_completed_containment(sample_ncr):
    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
        done_at=sample_ncr.detected_at + timedelta(hours=1),
    )

    now = containment_deadline(sample_ncr) + timedelta(hours=2)

    report = generate_overdue_containment_report(
        [sample_ncr], [containment], now=now
    )

    assert report == []

def test_report_excludes_pending_containment_before_deadline(sample_ncr):
    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
    )

    now = containment_deadline(sample_ncr) - timedelta(hours=1)

    report = generate_overdue_containment_report(
        [sample_ncr], [containment], now=now
    )

    assert report == []

def test_overdue_report_rejects_invalid_check_time(sample_ncr):
    with pytest.raises(
        DomainError,
        match="Report check time must be timezone-aware.",
    ):
        generate_overdue_containment_report(
            ncrs=[sample_ncr],
            containments=[],
            now=datetime.now(),
        )