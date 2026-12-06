
from datetime import datetime, timedelta

import pytest

from repeats.detect import detect_repeats, update_repeat_records

def test_detect_repeat_ncr():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
         "ncr_id": "NCR-001",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect",
         "detected_at": now - timedelta(days=60),
         "status": "open"
}
    ]

    result = detect_repeats(new_ncr, existing_ncrs, now)

    assert len(result) == 1
    assert result[0]["ncr_id"] == "NCR-001"


def test_different_item_is_not_repeat():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
            "ncr_id": "NCR-001",
            "item_id": "ITEM-202",
            "root_cause_category": "Material Defect",
            "detected_at": now - timedelta(days=60)
        }
    ]

    assert detect_repeats(new_ncr, existing_ncrs, now) == []


def test_different_category_is_not_repeat():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
            "ncr_id": "NCR-001",
            "item_id": "ITEM-101",
            "root_cause_category": "Operator Error",
            "detected_at": now - timedelta(days=60)
        }
    ]

    assert detect_repeats(new_ncr, existing_ncrs, now) == []


def test_old_ncr_is_not_repeat():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
            "ncr_id": "NCR-001",
            "item_id": "ITEM-101",
            "root_cause_category": "Material Defect",
            "detected_at": now - timedelta(days=181)
        }
    ]

    assert detect_repeats(new_ncr, existing_ncrs, now) == []


def test_same_ncr_id_is_ignored():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-001",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
            "ncr_id": "NCR-001",
            "item_id": "ITEM-101",
            "root_cause_category": "Material Defect",
            "detected_at": now - timedelta(days=10)
        }
    ]

    assert detect_repeats(new_ncr, existing_ncrs, now) == []


def test_missing_category_returns_empty_list():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": None
    }

    assert detect_repeats(new_ncr, [], now) == []


def test_update_repeat_flags():

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncr = {
        "ncr_id": "NCR-001",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    matching_ncrs = [existing_ncr]
    systemic_review_list = []

    update_repeat_records(
        new_ncr,
        matching_ncrs,
        systemic_review_list
    )

    assert new_ncr["repeat_flag"] is True
    assert existing_ncr["repeat_flag"] is True


def test_add_records_to_systemic_review_list():

    new_ncr = {"ncr_id": "NCR-002"}
    existing_ncr = {"ncr_id": "NCR-001"}

    systemic_review_list = []

    update_repeat_records(
        new_ncr,
        [existing_ncr],
        systemic_review_list
    )

    assert len(systemic_review_list) == 2
    assert new_ncr in systemic_review_list
    assert existing_ncr in systemic_review_list


def test_detect_repeat_closed_ncr():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
            "ncr_id": "NCR-001",
            "item_id": "ITEM-101",
            "root_cause_category": "Material Defect",
            "detected_at": now - timedelta(days=60),
            "status": "closed"
        }
    ]

    result = detect_repeats(new_ncr, existing_ncrs, now)

    assert len(result) == 1    


def test_detect_repeat_ignores_other_status():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
            "ncr_id": "NCR-001",
            "item_id": "ITEM-101",
            "root_cause_category": "Material Defect",
            "detected_at": now - timedelta(days=60),
            "status": "investigating"
        }
    ]

    result = detect_repeats(new_ncr, existing_ncrs, now)

    assert len(result) == 0


def test_detect_repeat_exactly_180_days_old():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
            "ncr_id": "NCR-001",
            "item_id": "ITEM-101",
            "root_cause_category": "Material Defect",
            "detected_at": now - timedelta(days=180),
            "status": "open"
        }
    ]

    result = detect_repeats(new_ncr, existing_ncrs, now)

    assert len(result) == 1
def test_detect_repeat_older_than_180_days():

    now = datetime(2026, 12, 5)

    new_ncr = {
        "ncr_id": "NCR-002",
        "item_id": "ITEM-101",
        "root_cause_category": "Material Defect"
    }

    existing_ncrs = [
        {
            "ncr_id": "NCR-001",
            "item_id": "ITEM-101",
            "root_cause_category": "Material Defect",
            "detected_at": now - timedelta(days=181),
            "status": "closed"
        }
    ]

    result = detect_repeats(new_ncr, existing_ncrs, now)

    assert len(result) == 0