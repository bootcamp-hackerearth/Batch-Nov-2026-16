from ncr.models import Status
from ncr.lifecycle.closure import ClosureFacts, failed_closure_conditions
from ncr.models import NCR,Status
from typing import Optional

ALLOWED = {
    Status.OPEN: [Status.CONTAINED],
    Status.CONTAINED: [Status.INVESTIGATING],
    Status.INVESTIGATING: [Status.CAPA_OPEN],
    Status.CAPA_OPEN: [Status.VERIFYING],
    Status.VERIFYING: [Status.CLOSED, Status.INVESTIGATING],
}

def lifecycle_transition_check(ncr:NCR,target:Status,closure: Optional[ClosureFacts]=None):
    """
    Returns None if the NCR status transition is allowed, else rejection code 409 or 422
    """

    if target not in ALLOWED.get(ncr.status,[]):
        return 409

    if target == Status.CLOSED:
        if closure is None or failed_closure_conditions(closure):
            return 422

    return None #The NCR status transition is allowed, it should be written to the transition_log and update the NCR status.