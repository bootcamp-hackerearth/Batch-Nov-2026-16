from dataclasses import replace
from datetime import datetime, timedelta, timezone
from ncr.models import RootCauseCategory
from ncr.repeats.detect import detect_repeats, systemic_review_list
from uuid import uuid4

def test_two_matching_ncrs_within_repeat_window_are_flagged(sample_ncr):
    new_ncr = sample_ncr
    new_ncr.detected_at = datetime.now(timezone.utc)

    old_ncr = replace(
        sample_ncr,
        ncr_id= uuid4(),
        detected_at=new_ncr.detected_at - timedelta(days=120),
        repeat_flag=False,
    )

    records = [
        (old_ncr, RootCauseCategory.MACHINE),
    ]

    flagged = detect_repeats(
        new_ncr=new_ncr,
        category=RootCauseCategory.MACHINE,
        ncr_records=records,
    )

    assert len(flagged) == 2
    assert all(ncr.repeat_flag for ncr in flagged)

    # Original objects should remain unchanged.
    assert new_ncr.repeat_flag is False
    assert old_ncr.repeat_flag is False

def test_different_item_is_not_considered_a_repeat(sample_ncr):
    old_ncr = replace(
        sample_ncr,
        ncr_id=__import__("uuid").uuid4(),
        item_id="ITEM-002",
        detected_at=datetime.now(timezone.utc) - timedelta(days=10),
    )

    flagged = detect_repeats(
        new_ncr=sample_ncr,
        category=RootCauseCategory.MACHINE,
        ncr_records=[(old_ncr, RootCauseCategory.MACHINE)],
    )

    assert flagged == []

def test_different_root_cause_category_is_not_a_repeat(sample_ncr):
    old_ncr = replace(
        sample_ncr,
        ncr_id=__import__("uuid").uuid4(),
        detected_at=datetime.now(timezone.utc) - timedelta(days=10),
    )

    flagged = detect_repeats(
        new_ncr=sample_ncr,
        category=RootCauseCategory.MACHINE,
        ncr_records=[(old_ncr, RootCauseCategory.MATERIAL)],
    )

    assert flagged == []

def test_ncr_outside_repeat_window_is_not_flagged(sample_ncr):
    old_ncr = replace(
        sample_ncr,
        ncr_id=__import__("uuid").uuid4(),
        detected_at=datetime.now(timezone.utc) - timedelta(days=200),
    )

    flagged = detect_repeats(
        new_ncr=sample_ncr,
        category=RootCauseCategory.MACHINE,
        ncr_records=[(old_ncr, RootCauseCategory.MACHINE)],
    )

    assert flagged == []

def test_missing_category_returns_no_repeats(sample_ncr):
    flagged = detect_repeats(
        new_ncr=sample_ncr,
        category=None,
        ncr_records=[],
    )

    assert flagged == []

def test_systemic_review_list_returns_oldest_first(sample_ncr):
    now = datetime.now(timezone.utc)

    newer = replace(
        sample_ncr,
        ncr_id=__import__("uuid").uuid4(),
        detected_at=now,
        repeat_flag=True,
    )

    older = replace(
        sample_ncr,
        ncr_id=__import__("uuid").uuid4(),
        detected_at=now - timedelta(days=10),
        repeat_flag=True,
    )

    result = systemic_review_list([newer, older])

    assert result == [older, newer]

def test_new_ncr_already_present_in_records_is_skipped(sample_ncr):
    new_ncr = sample_ncr
    now = datetime.now(timezone.utc)
    new_ncr.detected_at = now

    existing_record = replace(
        sample_ncr,
        detected_at=now - timedelta(days=5),
    )

    valid_repeat = replace(
        sample_ncr,
        ncr_id=uuid4(),
        detected_at=now - timedelta(days=10),
    )

    records = [
        (existing_record, RootCauseCategory.MACHINE),
        (valid_repeat, RootCauseCategory.MACHINE),
    ]

    flagged = detect_repeats(
        new_ncr=new_ncr,
        category=RootCauseCategory.MACHINE,
        ncr_records=records,
    )

    assert len(flagged) == 2
    assert [ncr.ncr_id for ncr in flagged] == [
        new_ncr.ncr_id,
        valid_repeat.ncr_id,
    ]