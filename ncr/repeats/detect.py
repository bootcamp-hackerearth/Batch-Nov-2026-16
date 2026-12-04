from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple
from dataclasses import replace
from ncr.config import REPEAT_WINDOW_DAYS
from ncr.models import NCR, RootCauseCategory

def detect_repeats(new_ncr: NCR,
                   category: Optional[RootCauseCategory],
                   ncr_records: List[Tuple[NCR,Optional[RootCauseCategory]]]) -> List[NCR]:
    """
    Repeat detection (F-07).

    Returns the new NCR and the earlier NCRs that match it (same item_id,
    same root cause category, detected within the repeat window), as copies
    with repeat_flag set to True. Returns an empty list if there is no repeat.
    """
    
    if category is None:
        return []

    cutoff = datetime.now(timezone.utc) - timedelta(days=REPEAT_WINDOW_DAYS)
    repeats: List[NCR] = []

    for ncr,ncr_category in ncr_records:
        if ncr.ncr_id == new_ncr.ncr_id: #it is the new ncr, already in the list
            continue
        if ncr.item_id != new_ncr.item_id: #if item_id is different, ncr is not related
            continue
        if ncr_category != category: #if category is different, the root cause is different and not considered repeat
            continue
        if ncr.detected_at < cutoff: #older than repeat window
            continue
        repeats.append(ncr)

    if not repeats:
        return []
    
    flagged: List[NCR] = []
    for ncr in [new_ncr]+repeats:
        flagged.append(replace(ncr, repeat_flag=True))
    return flagged

def systemic_review_list(ncrs: List[NCR]) -> List[NCR]:
    """Repeat NCRs listed on the systemic review report (F-07), oldest first."""
    repeats: List[NCR] = []
    for ncr in ncrs:
        if ncr.repeat_flag:
            repeats.append(ncr)
    return sorted(repeats, key=lambda ncr: ncr.detected_at)