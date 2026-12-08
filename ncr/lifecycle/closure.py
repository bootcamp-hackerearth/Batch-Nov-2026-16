from dataclasses import dataclass
from typing import List
from uuid import UUID
from ncr.models import CAPA,RCA,Containment,EffectivenessResult,CapaStatus,Role

@dataclass
class ClosureFacts:
    """
    According to R-06, an NCR closure requires:
    - Completed containment
    - Approved RCA
    - All CAPAs verified effective
    - A closing note
    - Quality Manager authorization
    """

    containment_done: bool
    rca_approved: bool
    all_capas_effective: bool
    closing_note_entered: bool
    actor_is_quality_manager: bool

def failed_closure_conditions(facts: ClosureFacts) -> List[str]:
    """List the reasons an NCR cannot close.
    Return every unmet condition so the caller can show the full list.
    """

    failed = []

    if not facts.containment_done:
        failed.append("containment not done")

    if not facts.rca_approved:
        failed.append("RCA not approved")

    if not facts.all_capas_effective:
        failed.append("CAPAs not all verified effective")

    if not facts.closing_note_entered:
        failed.append("closing note missing")

    if not facts.actor_is_quality_manager:
        failed.append("actor is not the quality manager")

    return failed

def build_closure_facts(
    ncr_id: UUID,
    containment: Containment | None,
    rca: RCA | None,
    capas: List[CAPA],
    closing_note: str | None,
    actor_role: Role,
) -> ClosureFacts:
    """Check whether the supplied records, closing note, and actor role allow closure.
    The containment, RCA, and every CAPA must belong to the NCR.
    Each CAPA must have an effective verification with evidence.
    """

    # Containment must exist, belong to this NCR and be completed.
    containment_done = (
        containment is not None
        and containment.ncr_id == ncr_id
        and containment.done_at is not None
    )

    # RCA must belong to this NCR and contain valid approval details.
    rca_approved = (
        rca is not None
        and rca.ncr_id == ncr_id
        and isinstance(rca.approved_by, str)
        and bool(rca.approved_by.strip())
        and rca.approved_at is not None
    )

    # At least one CAPA must exist, and every CAPA must be
    # verified effective and belong to this NCR.
    all_capas_effective = (
        len(capas) > 0
        and all(
            capa.ncr_id == ncr_id
            and capa.status == CapaStatus.VERIFIED
            and capa.effectiveness_result == EffectivenessResult.EFFECTIVE
            and capa.implemented_at is not None
            and isinstance(capa.evidence_ref, str)
            and bool(capa.evidence_ref.strip())
            for capa in capas
        )
    )

    # Closing note must contain non-whitespace characters.
    closing_note_entered = (
        isinstance(closing_note, str)
        and bool(closing_note.strip())
    )

    # Only a Quality Manager can authorize closure.
    actor_is_quality_manager = actor_role == Role.QUALITY_MANAGER

    return ClosureFacts(
        containment_done=containment_done,
        rca_approved=rca_approved,
        all_capas_effective=all_capas_effective,
        closing_note_entered=closing_note_entered,
        actor_is_quality_manager=actor_is_quality_manager,
    )