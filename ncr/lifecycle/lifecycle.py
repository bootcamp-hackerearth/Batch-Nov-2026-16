from data.storage import load_records, save_records

ALLOWED = {
    "open": ["contained"],
    "contained": ["investigating"],
    "investigating": ["capa_open"],
    "capa_open": ["verifying"],
    "verifying": ["closed", "investigating"]
}


class LifecycleTransitionError(Exception):

    def __init__(self, message, status_code):
        super().__init__(message)
        self.status_code = status_code


def validate_lifecycle_transition(
    current_status,
    new_status,
    containment_done=False,
    rca_approved=False,
    all_capas_verified=False,
    closing_note="",
    actor_role=""
):

    # Check whether the requested transition is allowed
    if new_status not in ALLOWED.get(current_status, []):
        raise LifecycleTransitionError(
            "Invalid lifecycle transition",
            409
        )

    # Check R-06 closure conditions
    if new_status == "closed":

        if not containment_done:
            raise LifecycleTransitionError(
                "Containment is not completed",
                422
            )

        if not rca_approved:
            raise LifecycleTransitionError(
                "RCA is not approved",
                422
            )

        if not all_capas_verified:
            raise LifecycleTransitionError(
                "All CAPAs are not verified effective",
                422
            )

        if not closing_note.strip():
            raise LifecycleTransitionError(
                "Closing note is required",
                422
            )

        if actor_role.lower() != "quality manager":
            raise LifecycleTransitionError(
                "Only a Quality Manager can close an NCR",
                422
            )

    return True


from datetime import datetime


def update_ncr_status(
    ncr_id,
    new_status,
    containment_done=False,
    rca_approved=False,
    all_capas_verified=False,
    closing_note="",
    actor_role="",
    actor=""
):

    # Load existing NCR records
    ncr_records = load_records()

    # Find the NCR using its ID
    for ncr in ncr_records:

        if ncr.get("ncr_id") == ncr_id:

            # Get current status
            current_status = ncr["status"]

            # Validate the requested transition
            validate_lifecycle_transition(
                current_status=current_status,
                new_status=new_status,
                containment_done=containment_done,
                rca_approved=rca_approved,
                all_capas_verified=all_capas_verified,
                closing_note=closing_note,
                actor_role=actor_role
            )

            # Create audit log entry
            transition = {
                "from_status": current_status,
                "to_status": new_status,
                "actor": actor,
                "time": datetime.now().isoformat()
            }

            # Add transition to audit history
            if "transition_log" not in ncr:
                ncr["transition_log"] = []

            ncr["transition_log"].append(transition)

            # Update NCR status
            ncr["status"] = new_status

            # Save updated records
            save_records(ncr_records)

            print(f"NCR status updated to {new_status}")

            return ncr

    raise ValueError("NCR not found")