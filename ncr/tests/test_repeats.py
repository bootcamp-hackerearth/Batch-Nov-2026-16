from dataclasses import replace
from datetime import datetime, timedelta, timezone
from uuid import uuid4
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
    """Add an audit transition with a specified timestamp."""

    entry = audit_log.record_transition(
        entity=Entity.NCR,
        entity_id=ncr.ncr_id,
        from_status=from_status.value,
        to_status=to_status.value,
        actor="Quality Manager",
    )

    audit_log._entries[-1] = replace(entry, at=at)

def test_two_matching_open_ncrs_are_flagged(sample_ncr, audit_log):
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
    flagged = detect_repeats(
        sample_ncr,
        None,
        [],
        audit_log,
    )

    assert flagged == []

def test_systemic_review_list_returns_oldest_first(sample_ncr):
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