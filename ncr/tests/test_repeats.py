import pytest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from unittest.mock import patch
from ncr.config import REPEAT_WINDOW_DAYS
from ncr.models import Entity, RootCauseCategory, Status
from ncr.repeats.detect import detect_repeats, systemic_review_list

def record_transition_at(
    audit_log,
    ncr,
    from_status: Status,
    to_status: Status,
    at: datetime,
):
    """Record an audit transition at a fixed time for a repeat-detection test.
    This lets the test place the event exactly where it needs to be in the window.
    """

    with patch("ncr.audit.log.datetime", wraps=datetime) as clock:
        clock.now.return_value = at
        audit_log.record_transition(
            entity=Entity.NCR,
            entity_id=ncr.ncr_id,
            from_status=from_status.value,
            to_status=to_status.value,
            actor="Quality Manager",
        )

def test_two_matching_open_ncrs_are_flagged(sample_ncr, audit_log):
    """Compare two open NCRs for the same item and root cause category.
    Both reports should be flagged when the older one qualifies.
    """
    new_ncr = sample_ncr
    new_ncr.detected_at = datetime.now(timezone.utc)

    old_ncr = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=new_ncr.detected_at - timedelta(days=120),
        repeat_flag=False,
    )

    records = [(old_ncr, RootCauseCategory.MACHINE)]

    flagged = detect_repeats(
        new_ncr,
        RootCauseCategory.MACHINE,
        records,
        audit_log,
    )

    assert len(flagged) == 2
    assert flagged == [new_ncr, old_ncr]
    assert new_ncr.repeat_flag is True
    assert old_ncr.repeat_flag is True

def test_different_item_is_not_a_repeat(sample_ncr, audit_log):
    """Compare reports with the same root cause category but different item IDs.
    The reports should stay unflagged.
    """
    old_ncr = replace(
        sample_ncr,
        ncr_id=uuid4(),
        item_id="ITEM-002",
        detected_at=datetime.now(timezone.utc) - timedelta(days=10),
    )

    flagged = detect_repeats(
        sample_ncr,
        RootCauseCategory.MACHINE,
        [(old_ncr, RootCauseCategory.MACHINE)],
        audit_log,
    )

    assert flagged == []
    assert sample_ncr.repeat_flag is False
    assert old_ncr.repeat_flag is False

def test_different_root_cause_category_is_not_a_repeat(
    sample_ncr,
    audit_log,
):
    """Compare reports for the same item with different root cause categories.
    The category difference should prevent a match.
    """
    old_ncr = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=datetime.now(timezone.utc) - timedelta(days=10),
    )

    flagged = detect_repeats(
        sample_ncr,
        RootCauseCategory.MACHINE,
        [(old_ncr, RootCauseCategory.MATERIAL)],
        audit_log,
    )

    assert flagged == []

def test_old_ncr_still_open_within_window_is_a_repeat(
    sample_ncr,
    audit_log,
):
    """Compare an NCR with an older matching report raised more than 180 days ago.
    It still qualifies if it stayed open during the window.
    """
    now = datetime.now(timezone.utc)

    old_ncr = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=now - timedelta(days=200),
    )

    flagged = detect_repeats(
        sample_ncr,
        RootCauseCategory.MACHINE,
        [(old_ncr, RootCauseCategory.MACHINE)],
        audit_log,
    )

    assert flagged == [sample_ncr, old_ncr]
    assert sample_ncr.repeat_flag is True
    assert old_ncr.repeat_flag is True

def test_old_ncr_closed_within_window_is_a_repeat(
    sample_ncr,
    audit_log,
):
    """Compare a new NCR with a matching report that closed during the window.
    The older report should qualify even though it was originally detected before the cutoff.
    """
    now = datetime.now(timezone.utc)

    old_ncr = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=now - timedelta(days=220),
    )

    record_transition_at(
        audit_log,
        old_ncr,
        Status.OPEN,
        Status.CONTAINED,
        now - timedelta(days=10),
    )
    record_transition_at(
        audit_log,
        old_ncr,
        Status.CONTAINED,
        Status.INVESTIGATING,
        now - timedelta(days=8),
    )
    record_transition_at(
        audit_log,
        old_ncr,
        Status.INVESTIGATING,
        Status.CAPA_OPEN,
        now - timedelta(days=6),
    )
    record_transition_at(
        audit_log,
        old_ncr,
        Status.CAPA_OPEN,
        Status.VERIFYING,
        now - timedelta(days=4),
    )
    record_transition_at(
        audit_log,
        old_ncr,
        Status.VERIFYING,
        Status.CLOSED,
        now - timedelta(days=2),
    )

    flagged = detect_repeats(
        sample_ncr,
        RootCauseCategory.MACHINE,
        [(old_ncr, RootCauseCategory.MACHINE)],
        audit_log,
    )

    assert flagged == [sample_ncr, old_ncr]
    assert old_ncr.repeat_flag is True

def test_old_ncr_not_open_or_closed_within_window_is_not_a_repeat(
    sample_ncr,
    audit_log,
):
    """Compare a new NCR with an older one that moved into investigation before the cutoff and
    stayed there.
    That history should leave both reports unflagged.
    """
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=REPEAT_WINDOW_DAYS)

    old_ncr = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=cutoff - timedelta(days=20),
    )

    record_transition_at(
        audit_log,
        old_ncr,
        Status.OPEN,
        Status.CONTAINED,
        cutoff - timedelta(days=10),
    )
    record_transition_at(
        audit_log,
        old_ncr,
        Status.CONTAINED,
        Status.INVESTIGATING,
        cutoff - timedelta(days=5),
    )

    flagged = detect_repeats(
        sample_ncr,
        RootCauseCategory.MACHINE,
        [(old_ncr, RootCauseCategory.MACHINE)],
        audit_log,
    )

    assert flagged == []
    assert sample_ncr.repeat_flag is False
    assert old_ncr.repeat_flag is False

def test_missing_category_returns_no_repeats(sample_ncr, audit_log):
    """Run repeat detection before the new NCR has a root cause category.
    The function should return no matches.
    """
    flagged = detect_repeats(
        sample_ncr,
        None,
        [],
        audit_log,
    )

    assert flagged == []

def test_systemic_review_list_returns_oldest_first(sample_ncr):
    """Build the systemic review list from flagged reports with different detection dates.
    The oldest report should appear first.
    """
    now = datetime.now(timezone.utc)

    newer = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=now,
        repeat_flag=True,
    )

    older = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=now - timedelta(days=10),
        repeat_flag=True,
    )

    result = systemic_review_list([newer, older])

    assert result == [older, newer]

def test_new_ncr_already_present_in_records_is_skipped(
    sample_ncr,
    audit_log,
):
    """Include the new report in the list of candidates while also supplying a real match.
    The new report should appear only once in the results.
    """
    new_ncr = sample_ncr
    now = datetime.now(timezone.utc)
    new_ncr.detected_at = now

    valid_repeat = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=now - timedelta(days=10),
    )

    records = [
        (new_ncr, RootCauseCategory.MACHINE),
        (valid_repeat, RootCauseCategory.MACHINE),
    ]

    flagged = detect_repeats(
        new_ncr,
        RootCauseCategory.MACHINE,
        records,
        audit_log,
    )

    assert flagged == [new_ncr, valid_repeat]
    assert new_ncr.repeat_flag is True
    assert valid_repeat.repeat_flag is True

@pytest.mark.parametrize(("age", "expected"), [(179, True), (180, True), (181, False)])
def test_closed_repeat_uses_closure_date_relative_to_detection(sample_ncr, audit_log, age, expected):
    """Check closures 179, 180, and 181 days before the new report was detected.
    The first two qualify, so the cutoff is inclusive and tied to detection time.
    """
    detected = sample_ncr.detected_at - timedelta(days=365)
    new = replace(sample_ncr, detected_at=detected)
    old = replace(new, ncr_id=uuid4(), detected_at=detected - timedelta(days=300), status=Status.CLOSED)
    record_transition_at(audit_log, old, Status.OPEN, Status.CONTAINED, old.detected_at + timedelta(days=1))
    record_transition_at(audit_log, old, Status.VERIFYING, Status.CLOSED, detected - timedelta(days=age))
    category = RootCauseCategory.MACHINE
    assert bool(detect_repeats(new, category, [(old, category)], audit_log)) is expected
