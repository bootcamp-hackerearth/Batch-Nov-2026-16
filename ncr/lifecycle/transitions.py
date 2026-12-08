from datetime import datetime, timezone
from ncr.lifecycle.closure import build_closure_facts, failed_closure_conditions
from ncr.models import CAPA, NCR, RCA, Status, Entity, Containment, Role, Severity, CapaStatus
from ncr.audit.log import AuditChange, AuditLog
from ncr.rca.rca import validate_approved_rca
from ncr.exceptions import InvalidTransitionError, ValidationError

ALLOWED = {
    Status.OPEN: [Status.CONTAINED],
    Status.CONTAINED: [Status.INVESTIGATING],
    Status.INVESTIGATING: [Status.CAPA_OPEN],
    Status.CAPA_OPEN: [Status.VERIFYING],
}

def validate_transition(
    ncr: NCR,
    target: Status,
    audit_log: AuditLog,
    containment: Containment | None = None,
    rca: RCA | None = None,
    capa: CAPA | None = None,
) -> None:
    """Check whether the NCR can move to the requested stage using the supplied records.
    CAPA work needs a matching approved RCA and CAPA, and verification needs an implemented
    CAPA.
    A reopened investigation needs an RCA approved after it reopened.
    """
    if not isinstance(target, Status):
        raise ValidationError("Invalid target status.")
    if target not in ALLOWED.get(ncr.status, []):
        raise InvalidTransitionError(f"Cannot move from {ncr.status.value} to {target.value}.")

    if target == Status.CONTAINED:
        if containment is None or containment.ncr_id != ncr.ncr_id or containment.done_at is None:
            raise ValidationError("Completed containment for this NCR is required.")
        if not ncr.detected_at <= containment.done_at <= datetime.now(timezone.utc):
            raise ValidationError("Containment completion must be between NCR detection and now.")
        if ncr.severity == Severity.CRITICAL and not containment.lot_hold:
            raise ValidationError("A critical NCR requires a confirmed hold.")

    if target == Status.CAPA_OPEN:
        if not isinstance(capa, CAPA) or capa.ncr_id != ncr.ncr_id:
            raise ValidationError("A CAPA belonging to this NCR is required.")
        if not isinstance(rca, RCA) or rca.ncr_id != ncr.ncr_id:
            raise ValidationError("An approved RCA for this NCR is required.")
        validate_approved_rca(rca)
        for entry in reversed(audit_log.entries()):
            if (
                entry.entity == Entity.NCR and entry.entity_id == ncr.ncr_id
                and entry.from_status == Status.VERIFYING.value
                and entry.to_status == Status.INVESTIGATING.value
            ):
                if rca.approved_at <= entry.at:
                    raise ValidationError("A new RCA approval is required after reopening.")
                break

    if target == Status.VERIFYING and (
        not isinstance(capa, CAPA) or capa.ncr_id != ncr.ncr_id
        or capa.status != CapaStatus.IMPLEMENTED or capa.implemented_at is None
    ):
        raise ValidationError("An implemented CAPA for this NCR is required.")

def transition_ncr(
    ncr: NCR,
    target: Status,
    actor: str,
    audit_log: AuditLog,
    containment: Containment | None = None,
    rca: RCA | None = None,
    capa: CAPA | None = None,
) -> None:
    """Advance an NCR after checking the next stage and the actor.
    Save the audit entry before changing the status in memory.
    """
    if not isinstance(actor, str) or not actor.strip():
        raise ValidationError("Actor cannot be empty.")
    validate_transition(ncr, target, audit_log, containment=containment, rca=rca, capa=capa)
    _record_transition(ncr, target, actor, audit_log)

def close_ncr(
    ncr: NCR,
    containment: Containment | None,
    rca: RCA | None,
    capas: list[CAPA],
    closing_note: str | None,
    actor: str,
    actor_role: Role,
    audit_log: AuditLog,
) -> None:
    """Close a verifying NCR when a Quality Manager supplies a note and the supporting records
    meet the closure rules.
    Pass the full CAPA list so every action is checked.
    The closing note is saved with the audit entry.
    """
    if ncr.status != Status.VERIFYING:
        raise InvalidTransitionError(f"Cannot close NCR from {ncr.status.value}.")

    facts = build_closure_facts(
        ncr_id=ncr.ncr_id,
        containment=containment,
        rca=rca,
        capas=capas,
        closing_note=closing_note,
        actor_role=actor_role,
    )
    failures = failed_closure_conditions(facts)
    if failures:
        raise ValidationError("Cannot close NCR: " + ", ".join(failures) + ".")

    audit_log.record_transitions([
        AuditChange(Entity.NCR, ncr.ncr_id, ncr.status.value, Status.CLOSED.value,
                    closing_note=closing_note)
    ], actor)
    ncr.status = Status.CLOSED

def _record_transition(ncr: NCR, target: Status, actor: str, audit_log: AuditLog) -> None:
    """Write the audit entry for an already validated NCR status change.
    Update the NCR in memory after the audit write succeeds.
    """
    audit_log.record_transition(
        entity=Entity.NCR,
        entity_id=ncr.ncr_id,
        from_status=ncr.status.value,
        to_status=target.value,
        actor=actor,
    )

    ncr.status = target