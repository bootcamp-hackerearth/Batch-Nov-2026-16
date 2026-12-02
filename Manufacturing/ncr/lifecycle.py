from ncr.audit import record_transition
ALLOWED_TRANSITIONS = {
    "open": ["contained"],
    "contained": ["investigating"],
    "investigating": ["capa_open"],
    "capa_open": ["verifying"],
    "verifying": ["closed", "investigating"],
}


class LifecycleTransitionError(Exception):
    def __init__(self, status_code, message):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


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
    """
    Validate an NCR status transition without modifying the database.
    """

    # Check whether the requested transition is allowed.
    if to_status not in ALLOWED_TRANSITIONS.get(from_status, []):
        raise LifecycleTransitionError(
            409,
            f"Invalid transition: {from_status} -> {to_status}",
        )

    # Check closure requirements when moving to closed.
    if to_status == "closed":
        if not containment_done:
            raise LifecycleTransitionError(
                422, "Containment is not complete"
            )

        if not rca_approved:
            raise LifecycleTransitionError(
                422, "RCA is not approved"
            )

        if not all_capas_effective:
            raise LifecycleTransitionError(
                422, "All CAPAs must be verified effective"
            )

        if not closing_note or not closing_note.strip():
            raise LifecycleTransitionError(
                422, "Closing note is required"
            )

        if actor_role != "quality_manager":
            raise LifecycleTransitionError(
                403, "Only a quality manager can close an NCR"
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

