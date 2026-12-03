from dataclasses import dataclass
from typing import List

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
