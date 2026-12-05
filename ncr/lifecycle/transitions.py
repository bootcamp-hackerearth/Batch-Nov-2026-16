from typing import Optional
from ncr.lifecycle.closure import ClosureFacts, failed_closure_conditions
from ncr.models import NCR, Status, Entity, Containment, Severity
from ncr.audit.log import AuditLog

ALLOWED = {
    Status.OPEN: [Status.CONTAINED],
    Status.CONTAINED: [Status.INVESTIGATING],
    Status.INVESTIGATING: [Status.CAPA_OPEN],
    Status.CAPA_OPEN: [Status.VERIFYING],
    Status.VERIFYING: [Status.CLOSED, Status.INVESTIGATING],
}

def lifecycle_transition_check(
    ncr: NCR,
    target: Status,
    closure: Optional[ClosureFacts] = None,
    containment: Optional[Containment] = None,
) -> Optional[int]:
    """
    Returns None if the NCR status transition is allowed,
    otherwise returns rejection code 409 or 422.
    """

    if target not in ALLOWED.get(ncr.status, []):
        return 409

    if target == Status.CLOSED:
        if closure is None or failed_closure_conditions(closure):
            return 422

    if target == Status.CONTAINED:
        if (
            containment is None
            or containment.ncr_id != ncr.ncr_id
            or containment.done_at is None
        ):
            return 422

        if ncr.severity == Severity.CRITICAL and not containment.lot_hold:
            return 422

    return None

def transition_ncr(
    ncr: NCR,
    target: Status,
    actor: str,
    audit_log: AuditLog,
    closure: Optional[ClosureFacts] = None,
    containment: Optional[Containment] = None,
) -> Optional[int]:
    """
    Validate and perform an NCR status transition.
    Records the transition in the audit log before updating the NCR status.
    Returns None on success, or a rejection code on failure.
    """

    if not actor.strip():
        raise ValueError("actor cannot be empty")

    error_code = lifecycle_transition_check(
        ncr=ncr,
        target=target,
        closure=closure,
        containment=containment,
    )

    if error_code is not None:
        return error_code

    from_status = ncr.status

    audit_log.record_transition(
        entity=Entity.NCR,
        entity_id=ncr.ncr_id,
        from_status=from_status.value,
        to_status=target.value,
        actor=actor,
    )

    ncr.status = target

    return None