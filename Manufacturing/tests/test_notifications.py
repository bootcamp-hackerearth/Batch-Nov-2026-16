
from ncr.intake.ncr import create_ncr
from ncr.notifications import notify_quality_manager


def create_test_ncr(severity):
    return create_ncr(
        source="incoming",
        item_id="PUMP-701",
        quantity=2,
        severity=severity,
        description="Notification test",
        detected_by="Inspector-01",
        lot_id="LOT-701",
    )


def test_critical_ncr_creates_notification():
    ncr = create_test_ncr("critical")
    notifications = []

    notification = notify_quality_manager(
        ncr,
        notifications=notifications,
    )

    assert notification is not None
    assert len(notifications) == 1
    assert notification.ncr_id == ncr.ncr_id
    assert notification.recipient == "Quality Manager"
    assert "Immediate attention required" in notification.message


def test_major_ncr_does_not_create_notification():
    ncr = create_test_ncr("major")
    notifications = []

    notification = notify_quality_manager(
        ncr,
        notifications=notifications,
    )

    assert notification is None
    assert notifications == []


def test_minor_ncr_does_not_create_notification():
    ncr = create_test_ncr("minor")
    notifications = []

    notification = notify_quality_manager(
        ncr,
        notifications=notifications,
    )

    assert notification is None
    assert notifications == []


def test_notification_uses_custom_recipient():
    ncr = create_test_ncr("critical")
    notifications = []

    notification = notify_quality_manager(
        ncr,
        notifications=notifications,
        recipient="Quality Head",
    )

    assert notification.recipient == "Quality Head"


def test_notification_has_created_timestamp():
    ncr = create_test_ncr("critical")
    notifications = []

    notification = notify_quality_manager(
        ncr,
        notifications=notifications,
    )

    assert notification.created_at is not None
    assert notification.read is False


def test_notification_can_be_marked_as_read():
    ncr = create_test_ncr("critical")
    notifications = []

    notification = notify_quality_manager(
        ncr,
        notifications=notifications,
    )

    notification.read = True

    assert notification.read is True
