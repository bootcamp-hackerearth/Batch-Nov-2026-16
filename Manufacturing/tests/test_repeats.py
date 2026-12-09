
from datetime import datetime, timedelta, timezone

from ncr.models import RCA
from ncr.intake.ncr import create_ncr
from ncr.repeats import find_repeat_ncrs


def create_test_ncr(item_id="PUMP-501", detected_at=None):
    ncr = create_ncr(
        source="incoming",
        item_id=item_id,
        quantity=2,
        severity="major",
        description="Repeat detection test",
        detected_by="Inspector-01",
        lot_id="LOT-501",
    )

    if detected_at is not None:
        ncr.detected_at = detected_at

    return ncr


def create_test_rca(ncr, category="material"):
    return RCA(
        ncr_id=ncr.ncr_id,
        method="5why",
        problem_statement="Material defect",
        cause_chain=["Why 1", "Why 2", "Why 3"],
        root_cause_category=category,
        approved_by="Engineer-01",
    )


def test_find_matching_repeat_ncr():
    reference_time = datetime.now(timezone.utc)

    old_ncr = create_test_ncr(
        detected_at=reference_time - timedelta(days=30)
    )
    new_ncr = create_test_ncr()

    old_rca = create_test_rca(old_ncr)

    matches = find_repeat_ncrs(
        new_ncr.item_id,
        "material",
        [old_ncr],
        [old_rca],
        reference_time=reference_time,
        new_ncr_id=new_ncr.ncr_id,
    )

    assert len(matches) == 1
    assert matches[0].ncr_id == old_ncr.ncr_id


def test_different_item_is_not_repeat():
    reference_time = datetime.now(timezone.utc)

    old_ncr = create_test_ncr("PUMP-501")
    new_ncr = create_test_ncr("PUMP-502")

    old_rca = create_test_rca(old_ncr)

    matches = find_repeat_ncrs(
        new_ncr.item_id,
        "material",
        [old_ncr],
        [old_rca],
        reference_time=reference_time,
    )

    assert matches == []


def test_different_root_cause_is_not_repeat():
    reference_time = datetime.now(timezone.utc)

    old_ncr = create_test_ncr()
    new_ncr = create_test_ncr()

    old_rca = create_test_rca(old_ncr, "machine")

    matches = find_repeat_ncrs(
        new_ncr.item_id,
        "material",
        [old_ncr],
        [old_rca],
        reference_time=reference_time,
    )

    assert matches == []


def test_ncr_outside_repeat_window_is_not_repeat():
    reference_time = datetime.now(timezone.utc)

    old_ncr = create_test_ncr(
        detected_at=reference_time - timedelta(days=200)
    )
    new_ncr = create_test_ncr()

    old_rca = create_test_rca(old_ncr)

    matches = find_repeat_ncrs(
        new_ncr.item_id,
        "material",
        [old_ncr],
        [old_rca],
        reference_time=reference_time,
    )

    assert matches == []


def test_new_ncr_is_excluded_from_repeat_results():
    reference_time = datetime.now(timezone.utc)

    new_ncr = create_test_ncr()
    new_rca = create_test_rca(new_ncr)

    matches = find_repeat_ncrs(
        new_ncr.item_id,
        "material",
        [new_ncr],
        [new_rca],
        reference_time=reference_time,
        new_ncr_id=new_ncr.ncr_id,
    )

    assert matches == []


def test_missing_item_id_returns_empty_list():
    matches = find_repeat_ncrs(
        "",
        "material",
        [],
        [],
    )

    assert matches == []


def test_missing_root_cause_returns_empty_list():
    matches = find_repeat_ncrs(
        "PUMP-501",
        "",
        [],
        [],
    )

    assert matches == []


def test_ncr_without_rca_is_not_repeat():
    reference_time = datetime.now(timezone.utc)

    old_ncr = create_test_ncr()
    new_ncr = create_test_ncr()

    matches = find_repeat_ncrs(
        new_ncr.item_id,
        "material",
        [old_ncr],
        [],
        reference_time=reference_time,
    )

    assert matches == []


def test_naive_datetime_is_handled():
    reference_time = datetime.now(timezone.utc)

    old_ncr = create_test_ncr(
        detected_at=datetime.now() - timedelta(days=10)
    )
    new_ncr = create_test_ncr()

    old_rca = create_test_rca(old_ncr)

    matches = find_repeat_ncrs(
        new_ncr.item_id,
        "material",
        [old_ncr],
        [old_rca],
        reference_time=reference_time,
    )

    assert len(matches) == 1
