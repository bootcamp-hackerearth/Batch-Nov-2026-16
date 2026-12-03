
from ncr.models import Notification


# Stores in-app notifications during application execution.
NOTIFICATIONS = []


def notify_quality_manager(
    ncr,
    notifications=None,
    recipient="Quality Manager"
):
    """Create an in-app notification for critical NCRs."""

    if ncr.severity != "critical":
        return None

    if notifications is None:
        notifications = NOTIFICATIONS

    message = (
        f"Critical NCR created for item {ncr.item_id}. "
        f"Lot ID: {ncr.lot_id or 'Not provided'}. "
        f"Immediate attention required."
    )

    notification = Notification(
        ncr_id=ncr.ncr_id,
        recipient=recipient,
        message=message,
    )

    notifications.append(notification)

    return notification
