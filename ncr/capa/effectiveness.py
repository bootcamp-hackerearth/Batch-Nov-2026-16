from dataclasses import replace
from datetime import datetime, timezone
from typing import Tuple
from ncr.models import CAPA, CapaStatus, EffectivenessResult

def record_effectiveness(
    capa: CAPA,
    result: EffectivenessResult,
    evidence_ref: str,
) -> Tuple[CAPA, bool]:
    """
    Record the effectiveness check result of a CAPA (F-05).
    Returns the updated CAPA and True if the NCR must be reopened for a new RCA.
    """
    if capa.status != CapaStatus.IMPLEMENTED:
        raise ValueError("CAPA must be implemented before the effectiveness check")

    if datetime.now(timezone.utc).date() < capa.effectiveness_check_due:
        raise ValueError("Effectiveness check is not due yet")

    if not evidence_ref.strip():
        raise ValueError("Evidence (data reference or record id) is required")

    if result == EffectivenessResult.EFFECTIVE:
        status = CapaStatus.VERIFIED
    else:
        status = capa.status

    updated = replace(capa, effectiveness_result=result, evidence_ref=evidence_ref, status=status)
    return updated, result == EffectivenessResult.NOT_EFFECTIVE