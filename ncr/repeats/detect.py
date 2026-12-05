from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple
from ncr.config import REPEAT_WINDOW_DAYS
from ncr.models import NCR, RootCauseCategory, Entity, Status
from ncr.audit.log import AuditLog

def was_open_or_closed_within_window(
    ncr: NCR,
    audit_log: AuditLog,
    cutoff: datetime,
    now: datetime,
) -> bool:
    """Check whether an NCR was open or closed during the repeat window."""

    entries = [
        entry
        for entry in audit_log.entries()
        if entry.entity == Entity.NCR and entry.entity_id == ncr.ncr_id
    ]

    entries.sort(key=lambda entry: entry.at)

    current_status = Status.OPEN
    period_start = ncr.detected_at

    for entry in entries:
        period_end = entry.at

        if (
            current_status in (Status.OPEN, Status.CLOSED)
            and period_start <= now
            and period_end >= cutoff
        ):
            return True

        current_status = Status(entry.to_status)
        period_start = entry.at

    return (
    current_status in (Status.OPEN, Status.CLOSED)
    and period_start <= now
    and now >= cutoff
)

def detect_repeats(
    new_ncr: NCR,
    category: Optional[RootCauseCategory],
    ncr_records: List[Tuple[NCR, Optional[RootCauseCategory]]],
    audit_log: AuditLog,
) -> List[NCR]:
    """
    Detect repeat NCRs using item ID, root-cause category and status history.
    Returns the actual NCR objects that were flagged, not copies.
    """

    if category is None:
        return []

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=REPEAT_WINDOW_DAYS)

    repeats: List[NCR] = []
    seen_ids = {new_ncr.ncr_id}

    for ncr, ncr_category in ncr_records:
        if ncr.ncr_id in seen_ids:
            continue

        if ncr.item_id != new_ncr.item_id:
            continue

        if ncr_category != category:
            continue

        if not was_open_or_closed_within_window(
            ncr=ncr,
            audit_log=audit_log,
            cutoff=cutoff,
            now=now,
        ):
            continue

        ncr.repeat_flag = True
        repeats.append(ncr)
        seen_ids.add(ncr.ncr_id)

    if not repeats:
        return []

    new_ncr.repeat_flag = True

    return [new_ncr] + repeats

def systemic_review_list(ncrs: List[NCR]) -> List[NCR]:
    """Return repeat NCRs for the systemic review report, oldest first."""

    repeats = [
        ncr
        for ncr in ncrs
        if ncr.repeat_flag
    ]

    return sorted(repeats, key=lambda ncr: ncr.detected_at)