from dataclasses import dataclass
from typing import List, Optional
from ncr.models import CAPA, RCA, Containment, EffectivenessResult

@dataclass
class ClosureFacts:
    """
    According to R-06, an NCR closure requires:
    * containment done
    * RCA approved
    * all CAPAs verified effective
    * closing note
    * actor is quality manager
    """

    containment_done : bool
    rca_approved : bool
    all_capas_effective : bool
    closing_note_entered : bool
    actor_is_quality_manager : bool

def failed_closure_conditions(facts: ClosureFacts) -> List[str]:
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
    containment: Optional[Containment],
    rca: Optional[RCA],
    capas: List[CAPA],
    closing_note: Optional[str],
    actor_is_quality_manager: bool,
) -> ClosureFacts:
    """Work out the five R-06 closure conditions from the NCR's records (F-06)."""

    #containment is done when it exists and has a done_at time
    containment_done = False
    if containment is not None and containment.done_at is not None:
        containment_done = True

    #the RCA model always has approved_by and approved_at so having an RCA means approved
    rca_approved = False
    if rca is not None:
        rca_approved = True

    #every CAPA must be recorded as effective and there must be at least one CAPA
    all_capas_effective = False
    if len(capas) > 0:
        all_capas_effective = True
        for capa in capas:
            if capa.effectiveness_result != EffectivenessResult.EFFECTIVE:
                all_capas_effective = False

    #the closing note must exist and not be blank
    closing_note_entered = False
    if closing_note is not None and closing_note.strip() != "":
        closing_note_entered = True

    return ClosureFacts(
        containment_done=containment_done,
        rca_approved=rca_approved,
        all_capas_effective=all_capas_effective,
        closing_note_entered=closing_note_entered,
        actor_is_quality_manager=actor_is_quality_manager,
    )