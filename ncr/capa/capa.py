from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from typing import Optional
from uuid import uuid4
from ncr.config import CORRECTIVE_DUE_DAYS,EFFECTIVENESS_DAYS,PREVENTIVE_DUE_DAYS
from ncr.models import CAPA, NCR, RCA, CapaStatus, CapaType, Entity, Status
from ncr.audit.log import AuditChange, AuditLog
from ncr.lifecycle.transitions import validate_transition
from ncr.rca.rca import validate_approved_rca
from ncr.exceptions import DomainError, ValidationError

def create_capa(
    rca: RCA,
    capa_type: CapaType,
    action: str,
    owner: str,
    due_date: date,
) -> CAPA:
    """Create an open CAPA from an approved RCA.
    The due date can be at most 30 days after approval for a corrective action or 60 days for a
    preventive action.
    The check date is set again when implementation is recorded.
    """

    if not isinstance(rca, RCA):
        raise DomainError("CAPA cannot be created without an approved RCA")

    validate_approved_rca(rca)

    if not isinstance(capa_type, CapaType):
        raise ValidationError("Invalid CAPA type")

    if not isinstance(due_date, date) or isinstance(due_date, datetime):
        raise ValidationError("CAPA due date must be a date")

    if capa_type == CapaType.CORRECTIVE:
        max_days = CORRECTIVE_DUE_DAYS
    else:
        max_days = PREVENTIVE_DUE_DAYS

    latest_due_date = rca.approved_at.date() + timedelta(days=max_days)

    if due_date > latest_due_date:
        raise DomainError(
            f"{capa_type.value} CAPA due_date cannot be later than "
            f"{latest_due_date}"
        )

    return CAPA(
        capa_id=uuid4(),
        ncr_id=rca.ncr_id,
        type=capa_type,
        action=action,
        owner=owner,
        due_date=due_date,
        status=CapaStatus.OPEN,
        implemented_at=None,
        effectiveness_check_due=(
            due_date + timedelta(days=EFFECTIVENESS_DAYS)
        ),
        effectiveness_result=None,
        evidence_ref=None,
    )

def mark_implemented(
    capa: CAPA,
    implemented_at: datetime,
    actor: str,
    audit_log: AuditLog,
    rca: RCA | None,
    ncr: NCR | None = None,
) -> CAPA:
    """Return an implemented copy of an open or in-progress CAPA and set its effectiveness check
    90 days later.
    The implementation time must fall between RCA approval and now.
    For rework, use a time at or after the failed check.
    """

    if capa.status not in (CapaStatus.OPEN, CapaStatus.IN_PROGRESS):
        raise DomainError(
            "Only an open or in-progress CAPA can be implemented"
        )

    if not isinstance(actor, str) or not actor.strip():
        raise ValidationError("Actor cannot be empty")

    if not isinstance(implemented_at, datetime):
        raise ValidationError("Implemented at must be a datetime.")
    if implemented_at.utcoffset() is None:
        raise ValidationError("Implemented at must be timezone-aware.")
    if implemented_at > datetime.now(timezone.utc):
        raise ValidationError("Implementation cannot be recorded in the future.")
    if ncr is not None and ncr.ncr_id != capa.ncr_id:
        raise ValidationError("CAPA does not belong to this NCR.")
    if rca is None or rca.ncr_id != capa.ncr_id:
        raise ValidationError("An approved RCA for this CAPA's NCR is required.")
    validate_approved_rca(rca)
    if implemented_at < rca.approved_at:
        raise ValidationError("Implementation cannot predate RCA approval.")
    if ncr is not None and implemented_at < ncr.detected_at:
        raise ValidationError("Implementation cannot predate NCR detection.")
    # A reimplementation must follow the check that sent the action for rework.
    if capa.effectiveness_result is not None:
        for entry in reversed(audit_log.entries()):
            if entry.entity == Entity.CAPA and entry.entity_id == capa.capa_id:
                if entry.to_status == CapaStatus.IN_PROGRESS.value and implemented_at < entry.at:
                    raise ValidationError("Reimplementation cannot predate the failed check.")
                break
    audit_log.check_capa_state(capa)

    updated = replace(
        capa,
        status=CapaStatus.IMPLEMENTED,
        implemented_at=implemented_at,
        effectiveness_check_due=(
            implemented_at.astimezone(timezone.utc).date() + timedelta(days=EFFECTIVENESS_DAYS)
        ),
        effectiveness_result=None,
        evidence_ref=None,
    )

    changes = [AuditChange(
        Entity.CAPA, capa.capa_id, capa.status.value, updated.status.value,
        implemented_at=implemented_at,
    )]
    if ncr is not None:
        if ncr.status == Status.INVESTIGATING:
            validate_transition(ncr, Status.CAPA_OPEN, audit_log, rca=rca, capa=capa)
            changes.append(AuditChange(Entity.NCR, ncr.ncr_id, ncr.status.value, Status.CAPA_OPEN.value))
        elif ncr.status not in (Status.CAPA_OPEN, Status.VERIFYING):
            raise DomainError("CAPA implementation requires an active CAPA workflow.")
    audit_log.record_transitions(changes, actor)
    if ncr is not None and ncr.status == Status.INVESTIGATING:
        ncr.status = Status.CAPA_OPEN
    return updated

def reopen_capa_for_rework(
    capa: CAPA,
    actor: str,
    audit_log: AuditLog,
) -> CAPA:
    """Move an implemented CAPA back to in progress and record the change in the audit log.
    Keep the same CAPA ID.
    """

    if capa.status != CapaStatus.IMPLEMENTED:
        raise DomainError(
            "Only an implemented CAPA can be reopened for rework"
        )

    if not isinstance(actor, str) or not actor.strip():
        raise ValidationError("Actor cannot be empty")

    audit_log.check_capa_state(capa)
    updated = replace(
        capa,
        status=CapaStatus.IN_PROGRESS,
    )

    audit_log.record_transition(
        entity=Entity.CAPA,
        entity_id=capa.capa_id,
        from_status=CapaStatus.IMPLEMENTED.value,
        to_status=CapaStatus.IN_PROGRESS.value,
        actor=actor,
    )

    return updated

def escalate_overdue_capa(capa: CAPA) -> Optional[str]:
    """Return an escalation message for an open CAPA whose due date has passed.
    A CAPA due today gets no escalation.
    """

    today = datetime.now(timezone.utc).date()

    if capa.status != CapaStatus.OPEN:
        return None

    if capa.due_date >= today:
        return None

    return (
        f"ESCALATION: CAPA {capa.capa_id} is overdue. "
        f"Owner: {capa.owner}. "
        f"Due date: {capa.due_date}. "
        "Action: Escalate to the Quality Manager."
    )
