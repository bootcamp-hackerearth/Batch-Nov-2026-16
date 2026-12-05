
from datetime import timedelta
from .validators import validate_due_date


def create_capa(
    capa_type,
    action_text,
    owner,
    rca_approved_at,
    due_date
):

    # Validate CAPA due date
    validate_due_date(
        capa_type,
        rca_approved_at,
        due_date
    )

    capa = {
        "type": capa_type.lower(),
        "action_text": action_text,
        "owner": owner,
        "rca_approved_at": rca_approved_at,
        "due_date": due_date,
        "status": "Open",
        "implemented_at": None,
        "effectiveness_check_due": None
    }

    return capa


def implement_capa(capa, implemented_at):

    # Check whether CAPA is already implemented
    if capa["implemented_at"] is not None:
        raise ValueError("CAPA is already implemented")

    # Store implementation date
    capa["implemented_at"] = implemented_at

    # Calculate effectiveness check date
    capa["effectiveness_check_due"] = (
        implemented_at + timedelta(days=90)
    )

    # Update status
    capa["status"] = "Implemented"

    return capa
