from dataclasses import replace
from datetime import datetime, timedelta, timezone
import pytest
from ncr.containment.containment import (
    add_containment,
    containment_deadline,
    generate_containment_reminder,
    generate_overdue_containment_report,
    is_containment_late,
)
from ncr.exceptions import DomainError, ValidationError
from ncr.models import Severity

def test_critical_ncr_automatically_places_lot_on_hold(sample_ncr):
    """Create containment for a critical NCR with a known lot.
    The containment record must mark that lot as held.
    """
    sample_ncr.severity = Severity.CRITICAL

    containment = add_containment(ncr=sample_ncr,action="Isolate affected material",owner="Quality Engineer")

    assert containment.lot_hold is True

def test_non_critical_ncr_does_not_automatically_place_lot_on_hold(sample_ncr):
    """Create containment for a major NCR.
    Its hold flag stays false unless the handler supplies one.
    """
    sample_ncr.severity = Severity.MAJOR

    containment = add_containment(ncr=sample_ncr,action="Inspect affected material",owner="Quality Engineer",)

    assert containment.lot_hold is False

def test_existing_lot_hold_is_preserved(sample_ncr):
    """Create containment with the hold flag already set.
    The new record must keep the supplied hold.
    """
    sample_ncr.severity = Severity.MAJOR

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
        lot_hold=True,
    )

    assert containment.lot_hold is True

def test_major_containment_deadline(sample_ncr):
    """Check the deadline for a major NCR.
    It falls 72 hours after detection.
        .
    """
    sample_ncr.severity = Severity.MAJOR

    deadline = containment_deadline(sample_ncr)

    assert deadline == sample_ncr.detected_at + timedelta(hours=72)

def test_minor_containment_deadline(sample_ncr):
    """Check the deadline for a minor NCR.
    It uses the same 72-hour limit as a major NCR.
        .
    """
    sample_ncr.severity = Severity.MINOR

    deadline = containment_deadline(sample_ncr)

    assert deadline == sample_ncr.detected_at + timedelta(hours=72)

def test_critical_containment_deadline(sample_ncr):
    """Check the deadline for a critical NCR.
    It falls 24 hours after detection.
        .
    """
    sample_ncr.severity = Severity.CRITICAL

    deadline = containment_deadline(sample_ncr)

    assert deadline == sample_ncr.detected_at + timedelta(hours=24)

def test_containment_deadline_rejects_invalid_severity(sample_ncr):
    """Ask for a deadline using an unknown severity.
    The function must reject the value.
        .
    """
    sample_ncr.severity = "urgent"

    with pytest.raises(
        DomainError,
        match="Invalid NCR severity.",
    ):
        containment_deadline(sample_ncr)

def test_completed_late_containment_is_flagged(sample_ncr):
    """Complete containment one minute after its deadline.
    The lateness check must use the completion time.
    """
    sample_ncr.detected_at -= timedelta(days=4)
    deadline = containment_deadline(sample_ncr)

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
        done_at=deadline + timedelta(minutes=1),
    )

    assert is_containment_late(sample_ncr, containment) is True

def test_completed_on_time_containment_is_not_flagged(sample_ncr):
    """Complete containment exactly at its deadline.
    It should count as on time.
        .
    """
    sample_ncr.detected_at -= timedelta(days=4)
    deadline = containment_deadline(sample_ncr)

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
        done_at=deadline,
    )

    assert is_containment_late(sample_ncr, containment) is False

def test_add_containment_rejects_done_at_before_detection(sample_ncr):
    """Try to complete containment before the defect was detected.
    The function must reject that order of events.
    """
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
    """Check an unfinished action after its deadline.
    The current time should make it overdue.
    """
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
    """Check an unfinished action before its deadline.
    It should still count as on time.
        .
    """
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
    """Ask for a reminder before a pending action's deadline.
    The message should identify the action as pending and include its owner.
    """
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
    """Ask for a reminder after the containment deadline.
    The message should mark the action overdue and show its owner.
    """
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
    """Ask for a reminder for an action that is already complete.
    The function should return an empty message.
    """
    sample_ncr.detected_at -= timedelta(days=4)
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
    """Pass a date and time without a time zone to the reminder check.
    The function must reject the timestamp.
    """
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
    """Run the overdue report after an unfinished action's deadline.
    The result should include the NCR and its containment record.
    """
    sample_ncr.severity = Severity.MAJOR

    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
    )

    now = containment_deadline(sample_ncr) + timedelta(hours=1)

    report = generate_overdue_containment_report(
        [sample_ncr],
        [containment],
        now=now,
    )

    assert len(report) == 1
    assert report[0][0] == sample_ncr
    assert report[0][1] == containment

def test_report_includes_ncr_without_containment_record(sample_ncr):
    """Run the overdue report for an NCR whose containment was never entered.
    The result should include the NCR with no containment record attached.
    """
    sample_ncr.severity = Severity.CRITICAL
    now = containment_deadline(sample_ncr) + timedelta(hours=1)

    report = generate_overdue_containment_report(
        [sample_ncr],
        [],
        now=now,
    )

    assert len(report) == 1
    assert report[0][0] == sample_ncr
    assert report[0][1] is None

def test_report_excludes_completed_containment(sample_ncr):
    """Run the overdue report after the deadline of a completed action.
    The action should stay off the report.
    """
    sample_ncr.detected_at -= timedelta(days=4)
    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
        done_at=sample_ncr.detected_at + timedelta(hours=1),
    )

    now = containment_deadline(sample_ncr) + timedelta(hours=2)

    report = generate_overdue_containment_report(
        [sample_ncr],
        [containment],
        now=now,
    )

    assert report == []

def test_report_excludes_pending_containment_before_deadline(sample_ncr):
    """Run the overdue report before a pending action is due.
    The report should omit that NCR.
    """
    containment = add_containment(
        ncr=sample_ncr,
        action="Inspect affected material",
        owner="Quality Engineer",
    )

    now = containment_deadline(sample_ncr) - timedelta(hours=1)

    report = generate_overdue_containment_report(
        [sample_ncr],
        [containment],
        now=now,
    )

    assert report == []

def test_overdue_report_rejects_invalid_check_time(sample_ncr):
    """Run the report with a date and time that has no time zone.
    The function must reject the timestamp.
    """
    with pytest.raises(
        DomainError,
        match="Report check time must be timezone-aware.",
    ):
        generate_overdue_containment_report(
            ncrs=[sample_ncr],
            containments=[],
            now=datetime.now(),
        )

@pytest.mark.parametrize(("field", "value"), [
    ("owner", " "), ("action", ""), ("done_at", datetime(2026, 1, 1)),
])
def test_containment_rejects_invalid_input(sample_ncr, field, value):
    """Try a blank owner, a blank action, and a completion date without a time zone.
    Each invalid field must produce a validation error.
    """
    values = {"owner": "Owner", "action": "Hold affected stock", "done_at": None}
    values[field] = value
    with pytest.raises(ValidationError):
        add_containment(sample_ncr, **values)


def test_serial_only_critical_hold_requires_handler_confirmation(sample_ncr):
    """Start critical containment for a serial-only NCR.
    The handler may save it as pending, and must confirm the hold before marking it complete.
    """
    sample_ncr.severity = Severity.CRITICAL
    sample_ncr.lot_id = None
    sample_ncr.serial_no = "SN-8"
    pending = add_containment(sample_ncr, "Identify affected stock", "Handler")
    assert pending.done_at is None and not pending.lot_hold
    now = datetime.now(timezone.utc)
    with pytest.raises(ValidationError, match="Confirm"):
        add_containment(sample_ncr, "Isolate stock", "Handler", now)
    completed = add_containment(sample_ncr, "Located and held stock", "Handler", now, True)
    assert completed.lot_hold and completed.done_at == now



def test_future_containment_cannot_be_recorded(sample_ncr):
    """Try to record a completion time in the future.
    The function must reject it.
        .
    """
    with pytest.raises(ValidationError, match="in the future"):
        add_containment(sample_ncr, "Isolate", "Handler", sample_ncr.detected_at + timedelta(days=1))
