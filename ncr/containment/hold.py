from ncr.models import NCR, Severity

def check_lot_hold(ncr: NCR) -> bool:
    """Check whether a critical NCR has a known lot that can be marked on hold.
    For a serial-only report, the containment handler confirms the hold.
    """
    return ncr.severity == Severity.CRITICAL and ncr.lot_id is not None