from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from typing import Optional
from uuid import uuid4
from ncr.config import CORRECTIVE_DUE_DAYS,EFFECTIVENESS_DAYS,PREVENTIVE_DUE_DAYS
from ncr.models import CAPA, RCA, CapaStatus, CapaType, Entity
from ncr.audit.log import AuditLog
from ncr.exceptions import DomainError

def create_capa(
    rca: RCA,
    capa_type: CapaType,
    action: str,
    owner: str,
    due_date: date,
) -> CAPA:
    """
    Create a CAPA for an approved RCA (F-04).
    """

    if rca is None:
        raise DomainError("CAPA cannot be created without an approved RCA")

    if not rca.approved_by.strip():
        raise DomainError("RCA must be approved before creating a CAPA")

    if rca.approved_at.tzinfo is None or rca.approved_at.utcoffset() is None:
        raise ValueError("RCA approval timestamp must be timezone-aware")

    if not isinstance(capa_type, CapaType):
        raise ValueError("Invalid CAPA type")

    if not action.strip():
        raise ValueError("CAPA action cannot be empty")

    if not owner.strip():
        raise ValueError("CAPA owner cannot be empty")

    if capa_type == CapaType.CORRECTIVE:
        max_days = CORRECTIVE_DUE_DAYS
    else:
        max_days = PREVENTIVE_DUE_DAYS

    latest_due_date = rca.approved_at.date() + timedelta(days=max_days)

    if due_date > latest_due_date:
        raise DomainError(
            f"{capa_type.value} CAPA due_date cannot be later than {latest_due_date}"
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
        effectiveness_check_due=due_date + timedelta(days=EFFECTIVENESS_DAYS),
        effectiveness_result=None,
        evidence_ref=None,
    )

def mark_implemented(
    capa: CAPA,
    implemented_at: datetime,
    actor: str,
    audit_log: AuditLog,
) -> CAPA:
    """
    Record that a CAPA was implemented (F-04).
    """

    if capa.status not in (CapaStatus.OPEN, CapaStatus.IN_PROGRESS):
        raise DomainError("Only an open or in-progress CAPA can be implemented")

    if not actor.strip():
        raise ValueError("actor cannot be empty")

    if implemented_at.tzinfo is None or implemented_at.utcoffset() is None:
        raise ValueError("implemented_at must be timezone-aware")

    audit_log.record_transition(
        entity=Entity.CAPA,
        entity_id=capa.capa_id,
        from_status=capa.status.value,
        to_status=CapaStatus.IMPLEMENTED.value,
        actor=actor,
    )

    return replace(
        capa,
        status=CapaStatus.IMPLEMENTED,
        implemented_at=implemented_at,
        effectiveness_check_due=(
            implemented_at.date() + timedelta(days=EFFECTIVENESS_DAYS)
        ),
        effectiveness_result=None,
        evidence_ref=None,
    )

def reopen_capa_for_rework(
    capa: CAPA,
    actor: str,
    audit_log: AuditLog,
) -> CAPA:
    """
    Reopen an ineffective CAPA for rework under the same CAPA ID.
    """

    if capa.status != CapaStatus.IMPLEMENTED:
        raise DomainError("Only an implemented CAPA can be reopened for rework")

    if not actor.strip():
        raise ValueError("actor cannot be empty")

    audit_log.record_transition(
        entity=Entity.CAPA,
        entity_id=capa.capa_id,
        from_status=CapaStatus.IMPLEMENTED.value,
        to_status=CapaStatus.IN_PROGRESS.value,
        actor=actor,
    )

    return replace(
        capa,
        status=CapaStatus.IN_PROGRESS,
    )

def escalate_overdue_capa(capa: CAPA) -> Optional[str]:
    """
    Generate an escalation message for an overdue open CAPA.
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