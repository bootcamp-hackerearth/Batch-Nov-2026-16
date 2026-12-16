from uuid import UUID, uuid4
from ncr.config import connect_db
from ncr.exceptions import NotificationError
from ncr.users import require_user

def notify(cursor, kind, recipient, ncr_id, message, capa_id=None, event_date=None):
    # A second run for the same due date must not send another reminder.
    key = f"{kind}:{recipient}:{capa_id or ncr_id}:{event_date}"
    cursor.execute("""
        INSERT INTO notification
            (notification_id, ncr_id, capa_id, recipient_id, type, message, created_at, dedup_key)
        VALUES (%s, %s, %s, %s, %s, %s, UTC_TIMESTAMP(6), %s)
        ON DUPLICATE KEY UPDATE dedup_key = dedup_key
    """, (uuid4().hex, ncr_id, capa_id, recipient, kind, message, key))

    # Delivery means the alert is visible in the recipient's in-app inbox.
    cursor.execute("""
        UPDATE notification SET status = 'sent', sent_at = UTC_TIMESTAMP(6)
        WHERE dedup_key = %s AND status IN ('pending', 'failed')
    """, (key,))

def notify_managers(cursor, kind, ncr_id, message, capa_id=None, event_date=None):
    cursor.execute("SELECT user_id FROM users WHERE `role` = 'quality_manager' AND is_active = TRUE")
    managers = cursor.fetchall()

    if not managers:
        raise NotificationError("No active quality manager is available.")
    
    for manager in managers:
        notify(cursor, kind, manager["user_id"], ncr_id, message, capa_id, event_date)

def get_notifications(db_name, actor):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        recipient = require_user(cursor, actor)
        cursor.execute("""
            SELECT ncr_id, capa_id, type, message, sent_at FROM notification
            WHERE recipient_id = %s AND status = 'sent' ORDER BY sent_at DESC""", (recipient,))
        alerts = cursor.fetchall()

    for alert in alerts:
        alert["ncr_id"] = str(UUID(alert["ncr_id"]))

        if alert["capa_id"]:
            alert["capa_id"] = str(UUID(alert["capa_id"]))
        alert["sent_at"] = alert["sent_at"].isoformat() + "Z"

    return alerts