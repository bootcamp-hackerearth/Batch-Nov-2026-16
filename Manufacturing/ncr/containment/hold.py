from ncr.models import Containment


def create_automatic_lot_hold(ncr):
    """Apply an automatic lot hold when a critical NCR is created."""

    if ncr.severity != "critical":
        return None

    return Containment(
        ncr_id=ncr.ncr_id,
        action="Automatic lot hold applied for critical NCR",
        owner="System",
        done_at=None,
        lot_hold=True,
    )
