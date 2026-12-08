from collections import defaultdict
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from ncr.audit.log import AuditEntry, AuditLog
from ncr.config import REPEAT_WINDOW_DAYS
from ncr.models import Entity, NCR, RootCauseCategory, Status

def was_open_or_closed_within_window(
    ncr: NCR,
    audit_log: AuditLog,
    cutoff: datetime,
    now: datetime,
) -> bool:
    """Check an NCR's own audit history against the supplied time window.
    It qualifies if it was open during the window or closed within it.
    """

    entries = [
        entry
        for entry in audit_log.entries()
        if (
            entry.entity == Entity.NCR
            and entry.entity_id == ncr.ncr_id
        )
    ]

    return _matches_window(ncr, entries, cutoff, now)

def _matches_window(
    ncr: NCR, entries: list[AuditEntry], cutoff: datetime, now: datetime
) -> bool:
    """Read the status changes in time order to see whether the NCR qualifies as a repeat.
    An open period must overlap the window, and a closure at the exact cutoff time counts.
    """
    entries = sorted(entries, key=lambda entry: entry.at)

    if ncr.detected_at > now:
        return False

    # A closed report qualifies on the date of its closure. Open periods
    # qualify when they overlap the window as of the new report's detection.
    if not entries:
        return ncr.status == Status.OPEN

    status = Status(entries[0].from_status)
    for entry in entries:
        if entry.at > now:
            break
        if status == Status.OPEN and entry.at > cutoff:
            return True
        status = Status(entry.to_status)
        if status == Status.CLOSED and entry.at >= cutoff:
            return True
    return status == Status.OPEN

def detect_repeats(
    new_ncr: NCR,
    category: Optional[RootCauseCategory],
    ncr_records: List[Tuple[NCR, Optional[RootCauseCategory]]],
    audit_log: AuditLog,
) -> List[NCR]:
    """Find older NCRs with the same item and root cause category in the 180-day window ending
    at the new NCR's detection time.
    Set the repeat flag on the new NCR and each matching record.
    """

    if category is None:
        return []

    now = new_ncr.detected_at
    cutoff = now - timedelta(days=REPEAT_WINDOW_DAYS)

    histories = defaultdict(list)
    for entry in audit_log.entries():
        if entry.entity == Entity.NCR:
            histories[entry.entity_id].append(entry)

    repeats: List[NCR] = []
    seen_ids = {new_ncr.ncr_id}

    for ncr, ncr_category in ncr_records:
        if ncr.ncr_id in seen_ids:
            continue

        if ncr.item_id != new_ncr.item_id:
            continue

        if ncr_category != category:
            continue

        if not _matches_window(ncr, histories[ncr.ncr_id], cutoff, now):
            continue

        ncr.repeat_flag = True
        repeats.append(ncr)
        seen_ids.add(ncr.ncr_id)

    if not repeats:
        return []

    new_ncr.repeat_flag = True

    return [new_ncr] + repeats

def systemic_review_list(ncrs: List[NCR]) -> List[NCR]:
    """Collect the NCRs already marked as repeats.
    Return them oldest first by detection time for the review report.
    """

    repeats = [
        ncr
        for ncr in ncrs
        if ncr.repeat_flag
    ]

    return sorted(
        repeats,
        key=lambda ncr: ncr.detected_at,
    )