from ncr.audit import record_transition
from .closure import LifecycleTransitionError, validate_ncr_closure


ALLOWED_TRANSITIONS = {
    "open": ["contained"],
    "contained": ["investigating"],
    "investigating": ["capa_open"],
    "capa_open": ["verifying"],
    "verifying": ["closed", "investigating"],
}


def validate_ncr_transition(
    from_status,
    to_status,
    *,
    containment_done=False,
    rca_approved=False,
    all_capas_effective=False,
    closing_note=None,
    actor_role=None,
):
    """Validate an NCR status transition without modifying the database."""

    if to_status not in ALLOWED_TRANSITIONS.get(from_status, []):
        raise LifecycleTransitionError(
            409,
            f"Invalid transition: {from_status} -> {to_status}",
        )

    if to_status == "closed":
        validate_ncr_closure(
            containment_done=containment_done,
            rca_approved=rca_approved,
            all_capas_effective=all_capas_effective,
            closing_note=closing_note,
            actor_role=actor_role,
        )

    return True


def transition_ncr(
    ncr,
    to_status,
    *,
    audit_logs=None,
    actor="System",
    **validation_options
):
    """Validate, update NCR status, and record the transition."""

    validate_ncr_transition(
        ncr.status,
        to_status,
        **validation_options
    )

    old_status = ncr.status
    ncr.status = to_status

    if audit_logs is not None:
        record_transition(
            logs=audit_logs,
            entity="NCR",
            entity_id=ncr.ncr_id,
            from_status=old_status,
            to_status=to_status,
            actor=actor
        )

    return ncr
