from config import REPEAT_WINDOW_DAYS
from datetime import datetime, timedelta, timezone


def find_repeat_ncrs(
    new_item_id,
    new_root_cause_category,
    existing_ncrs,
    existing_rcas,
    reference_time=None,
    new_ncr_id=None,
):
    """
    Find previous NCRs with the same item ID and root cause
    category within the previous 180 days.

    Returns the matching NCR objects without modifying them.
    """

    if not new_item_id or not new_root_cause_category:
        return []

    reference_time = reference_time or datetime.now(timezone.utc)
    cutoff_time = reference_time - timedelta(days=REPEAT_WINDOW_DAYS)

    rca_categories = {
        rca.ncr_id: rca.root_cause_category
        for rca in existing_rcas
    }

    matching_ncrs = []

    for ncr in existing_ncrs:

        if ncr.ncr_id == new_ncr_id:
            continue

        if ncr.item_id != new_item_id:
            continue

        if rca_categories.get(ncr.ncr_id) != new_root_cause_category:
            continue

        if ncr.detected_at is None:
            continue

        detected_at = ncr.detected_at

        if detected_at.tzinfo is None:
            detected_at = detected_at.replace(tzinfo=timezone.utc)

        if cutoff_time <= detected_at <= reference_time:
            matching_ncrs.append(ncr)

    return matching_ncrs
