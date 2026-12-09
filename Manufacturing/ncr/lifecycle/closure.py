class LifecycleTransitionError(Exception):
    def __init__(self, status_code, message):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


def validate_ncr_closure(
    *,
    containment_done=False,
    rca_approved=False,
    all_capas_effective=False,
    closing_note=None,
    actor_role=None,
):
    """Validate the requirements for closing an NCR."""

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
