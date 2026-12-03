
from datetime import date, timedelta, datetime, timezone

from config import (
    CORRECTIVE_DUE_DAYS,
    PREVENTIVE_DUE_DAYS,
    EFFECTIVENESS_DAYS,
)

from ncr.models import CAPA


ALLOWED_CAPA_TYPES = {"corrective", "preventive"}



def create_capa(ncr, action_type, action, owner, rca):
    """Create a CAPA using the RCA approval date for its deadline."""

    if action_type not in ALLOWED_CAPA_TYPES:
        raise ValueError("CAPA type must be corrective or preventive")

    if not action or not action.strip():
        raise ValueError("CAPA action is required")

    if not owner or not owner.strip():
        raise ValueError("CAPA owner is required")

    if rca.ncr_id != ncr.ncr_id:
        raise ValueError("RCA does not belong to this NCR")

    if not rca.approved_by or not rca.approved_at:
        raise ValueError("RCA must be approved before CAPA creation")

    if action_type == "corrective":
        due_days = CORRECTIVE_DUE_DAYS
    else:
        due_days = PREVENTIVE_DUE_DAYS

    approval_date = rca.approved_at.date()
    due_date = approval_date + timedelta(days=due_days)

    return CAPA(
        ncr_id=ncr.ncr_id,
        action_type=action_type,
        action=action,
        owner=owner,
        due_date=due_date,
    )



def mark_capa_implemented(capa):
    """Mark CAPA as implemented and set effectiveness check date."""

    capa.status = "implemented"
    capa.implemented_at = datetime.now(timezone.utc)

    capa.effectiveness_check_due = (
        date.today() + timedelta(days=EFFECTIVENESS_DAYS)
    )

    return capa


def verify_capa_effectiveness(
    capa,
    ncr,
    result,
    evidence_ref,
    reference_date=None,
):
    """Record CAPA effectiveness verification."""

    if capa.status != "implemented":
        raise ValueError("CAPA must be implemented first")

    if result not in {"effective", "not_effective"}:
        raise ValueError("Result must be effective or not_effective")

    if not evidence_ref or not evidence_ref.strip():
        raise ValueError("Evidence reference is required")

    reference_date = reference_date or date.today()

    if reference_date < capa.effectiveness_check_due:
        raise ValueError("Effectiveness check date has not arrived")

    if capa.ncr_id != ncr.ncr_id:
        raise ValueError("CAPA does not belong to this NCR")

    capa.effectiveness_result = result
    capa.evidence_ref = evidence_ref

    if result == "not_effective":
        from ncr.lifecycle import transition_ncr

        transition_ncr(
            ncr,
            "investigating",
            audit_logs=[],
            actor="CAPA Verification"
        )

    return capa


def approve_capa(capa, rca, approved_by, approver_role):
    """Approve CAPA only after the related RCA is approved."""

    if capa.ncr_id != rca.ncr_id:
        raise ValueError("RCA does not belong to this NCR")

    if not rca.approved_by or not rca.approved_at:
        raise ValueError("RCA must be approved before CAPA approval")

    if not approved_by or not approved_by.strip():
        raise ValueError("CAPA approver is required")

    if approver_role != "quality_manager":
        raise ValueError("Only a quality manager can approve CAPA")

    capa.approved_by = approved_by
    capa.approved_at = datetime.now(timezone.utc)

    return capa

