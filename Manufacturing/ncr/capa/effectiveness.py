from datetime import date, timedelta, datetime, timezone

from config import EFFECTIVENESS_DAYS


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
