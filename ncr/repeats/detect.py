from datetime import datetime, timedelta


def detect_repeats(new_ncr, existing_ncrs, now=None):

    if now is None:
        now = datetime.now()

    item_id = new_ncr.get("item_id")
    category = new_ncr.get("root_cause_category")
    new_ncr_id = new_ncr.get("ncr_id")

    # If RCA category is not available, repeat detection cannot happen
    if not category:
        return []

    # Check records from the last 180 days
    cutoff_date = now - timedelta(days=180)

    matching_ncrs = []

    for ncr in existing_ncrs:

        if ncr.get("ncr_id") == new_ncr_id:
            continue

        if ncr.get("item_id") != item_id:
            continue

        if ncr.get("root_cause_category") != category:
            continue

        # Check whether NCR is open or closed
        if ncr.get("status") not in ["open", "closed"]:
            continue

        detected_at = ncr.get("detected_at")

        if not detected_at:
            continue

        if isinstance(detected_at, str):
            detected_at = datetime.fromisoformat(detected_at)

        if detected_at >= cutoff_date and detected_at <= now:
            matching_ncrs.append(ncr)

    return matching_ncrs


def update_repeat_records(new_ncr, matching_ncrs, systemic_review_list):

    if not matching_ncrs:
        return systemic_review_list

    # Mark the new NCR as a repeat
    new_ncr["repeat_flag"] = True

    # Add the new NCR to systemic review list
    if new_ncr not in systemic_review_list:
        systemic_review_list.append(new_ncr)

    # Mark existing matching NCRs as repeats
    for ncr in matching_ncrs:

        ncr["repeat_flag"] = True

        if ncr not in systemic_review_list:
            systemic_review_list.append(ncr)

    return systemic_review_list