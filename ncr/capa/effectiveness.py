from dataclasses import replace
from datetime import datetime, timezone
from typing import Tuple, Optional
from ncr.models import CAPA, CapaStatus, EffectivenessResult, Entity, Status, NCR
from ncr.audit.log import AuditLog
from ncr.lifecycle.transitions import transition_ncr
from ncr.exceptions import DomainError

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

    if capa.effectiveness_result is not None:
        raise DomainError("Effectiveness result has already been recorded")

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

def verify_capa(
    ncr: NCR,
    capa: CAPA,
    result: EffectivenessResult,
    evidence_ref: str,
    actor: str,
    audit_log: AuditLog,
) -> CAPA:
    """
    Record the effectiveness result and enforce R-05.
    A not_effective result moves the NCR back to investigating for a new RCA.
    """
    updated, reopen = record_effectiveness(capa, result, evidence_ref, actor, audit_log)

    if reopen:
        code = transition_ncr(ncr, Status.INVESTIGATING, actor, audit_log)
        if code is not None:
            raise ValueError(f"NCR cannot be reopened (rejected with code {code})")

    return updated

def create_effectiveness_reminder(capa: CAPA) -> Optional[str]:
    today = datetime.now(timezone.utc).date()

    if capa.status != CapaStatus.IMPLEMENTED:
        return None

    if capa.effectiveness_check_due > today:
        return None

    if capa.effectiveness_result is not None:
        return None

    return (
        f"Reminder: Effectiveness check for CAPA {capa.capa_id} "
        f"is due on {capa.effectiveness_check_due}."
    )