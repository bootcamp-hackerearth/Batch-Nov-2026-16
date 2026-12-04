from dataclasses import replace
from datetime import datetime, timezone
from typing import Tuple
from ncr.models import CAPA, CapaStatus, EffectivenessResult, Entity
from ncr.audit.log import AuditLog

def record_effectiveness(
    capa: CAPA,
    result: EffectivenessResult,
    evidence_ref: str,
    actor: str,
    audit_log: AuditLog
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

    if not actor.strip():
        raise ValueError("actor cannot be empty")

    if result == EffectivenessResult.EFFECTIVE:
        status = CapaStatus.VERIFIED
    else:
        status = capa.status

    if status != capa.status:
        audit_log.record_transition(
            entity=Entity.CAPA,
            entity_id=capa.capa_id,
            from_status=capa.status.value,
            to_status=status.value,
            actor=actor,
        )

    updated = replace(capa, effectiveness_result=result, evidence_ref=evidence_ref, status=status)
    return updated, result == EffectivenessResult.NOT_EFFECTIVE