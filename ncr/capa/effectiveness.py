from dataclasses import replace
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from ncr.models import (
    CAPA,
    CapaStatus,
    EffectivenessResult,
    Entity,
    Status,
    NCR,
)
from ncr.audit.log import AuditChange, AuditLog
from ncr.config import EFFECTIVENESS_DAYS
from ncr.lifecycle.transitions import validate_transition
from ncr.exceptions import DomainError, InvalidTransitionError, ValidationError

def _prepare_effectiveness(
    capa: CAPA,
    result: EffectivenessResult,
    evidence_ref: str,
    actor: str,
) -> CAPA:
    """Validate the submitted check and build an updated copy of the CAPA.
    Implementation, the 90-day wait, an actor, and evidence are required.
    This step prepares the change for the audit write.
    """
    if capa.effectiveness_result is not None:
        raise DomainError(
            "Effectiveness result has already been recorded"
        )

    if capa.status != CapaStatus.IMPLEMENTED or capa.implemented_at is None:
        raise DomainError(
            "CAPA must be implemented before the effectiveness check"
        )

    if not isinstance(result, EffectivenessResult):
        raise ValidationError("Invalid effectiveness result")

    now = datetime.now(timezone.utc)
    if capa.implemented_at > now:
        raise ValidationError("Implementation cannot be recorded in the future.")
    earliest_check = (
        capa.implemented_at.astimezone(timezone.utc).date() + timedelta(days=EFFECTIVENESS_DAYS)
    )
    if now.date() < max(earliest_check, capa.effectiveness_check_due):
        raise DomainError("Effectiveness check is not due yet")

    if not isinstance(actor, str) or not actor.strip():
        raise ValidationError("Actor cannot be empty")

    if not isinstance(evidence_ref, str) or not evidence_ref.strip():
        raise ValidationError("Evidence reference cannot be empty.")

    if result == EffectivenessResult.EFFECTIVE:
        new_status = CapaStatus.VERIFIED
    else:
        new_status = CapaStatus.IN_PROGRESS

    return replace(
        capa,
        status=new_status,
        effectiveness_result=result,
        evidence_ref=evidence_ref,
    )

def record_effectiveness(
    capa: CAPA,
    result: EffectivenessResult,
    evidence_ref: str,
    actor: str,
    audit_log: AuditLog,
) -> Tuple[CAPA, bool]:
    """Record a successful check on a CAPA and return the updated record with a false reopening
    flag.
    An ineffective check must go through verify_capa with the parent NCR.
    """
    updated = _prepare_effectiveness(capa, result, evidence_ref, actor)
    if result == EffectivenessResult.NOT_EFFECTIVE:
        raise ValidationError("Use verify_capa with the parent NCR for an ineffective result.")
    audit_log.check_capa_state(capa)
    audit_log.record_transitions([
        AuditChange(Entity.CAPA, capa.capa_id, capa.status.value, updated.status.value,
                    effectiveness_result=result.value, evidence_ref=evidence_ref)
    ], actor)
    return updated, False


def verify_capa(
    ncr: NCR,
    capa: CAPA,
    result: EffectivenessResult,
    evidence_ref: str,
    actor: str,
    audit_log: AuditLog,
) -> CAPA:
    """Record an effectiveness result for a CAPA that belongs to the supplied NCR.
    An ineffective result sends the CAPA back for rework and reopens the NCR for investigation.
    The related status changes are written to the audit log together.
    """

    if capa.ncr_id != ncr.ncr_id:
        raise ValidationError("CAPA does not belong to this NCR.")

    if ncr.status not in (Status.CAPA_OPEN, Status.VERIFYING):
        raise InvalidTransitionError("NCR cannot be verified or reopened from its current status")

    updated = _prepare_effectiveness(capa, result, evidence_ref, actor)
    audit_log.check_capa_state(capa)
    changes = []
    if ncr.status == Status.CAPA_OPEN:
        validate_transition(ncr, Status.VERIFYING, audit_log, capa=capa)
        changes.append(AuditChange(Entity.NCR, ncr.ncr_id, ncr.status.value, Status.VERIFYING.value))

    changes.append(AuditChange(
        Entity.CAPA, capa.capa_id, capa.status.value, updated.status.value,
        effectiveness_result=result.value, evidence_ref=evidence_ref,
    ))
    target = Status.VERIFYING
    if result == EffectivenessResult.NOT_EFFECTIVE:
        target = Status.INVESTIGATING
        changes.append(AuditChange(Entity.NCR, ncr.ncr_id, Status.VERIFYING.value, target.value))

    audit_log.record_transitions(changes, actor)
    ncr.status = target
    return updated

def create_effectiveness_reminder(capa: CAPA) -> Optional[str]:
    """Return a reminder for an implemented CAPA whose check is due.
    Once a result exists, the CAPA no longer needs a reminder.
    """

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