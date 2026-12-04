from ncr.models import NCR, Severity

def check_lot_hold(ncr: NCR) -> bool:
    return ncr.severity == Severity.CRITICAL #checks if ncr is critical