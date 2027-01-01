from uuid import UUID, uuid4
from ncr.config import connect_db
from ncr.exceptions import NotificationError, ReportError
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
            SELECT a.notification_id, a.ncr_id, a.capa_id, a.type, a.message, a.sent_at,
                   a.read_at IS NOT NULL AS is_read, n.item_id, n.description, c.action,
                   CASE a.type
                       WHEN 'critical' THEN n.status <> 'open'
                       WHEN 'overdue' THEN c.status NOT IN ('open', 'in_progress')
                       ELSE c.status <> 'implemented' OR c.implemented_at > a.sent_at
                   END AS resolved
            FROM notification a JOIN ncr n ON n.ncr_id = a.ncr_id
            LEFT JOIN capa c ON c.capa_id = a.capa_id
            WHERE a.recipient_id = %s AND a.status = 'sent'
            ORDER BY a.sent_at DESC, a.notification_id""", (recipient,))
        alerts = cursor.fetchall()

    for alert in alerts:
        alert["notification_id"] = str(UUID(alert["notification_id"]))
        alert["is_read"] = bool(alert["is_read"])
        alert["resolved"] = bool(alert["resolved"])
        alert["ncr_id"] = str(UUID(alert["ncr_id"]))

        if alert["capa_id"]:
            alert["capa_id"] = str(UUID(alert["capa_id"]))
        alert["sent_at"] = alert["sent_at"].isoformat() + "Z"

    return alerts

def mark_notifications(db_name, data):
    if not isinstance(data, dict) or not isinstance(data.get("read"), bool):
        raise ReportError("A boolean read value is required.")
    if data.get("all") is True and data["read"] and "notification_id" not in data:
        target = None
    else:
        try:
            target = UUID(str(data.get("notification_id"))).hex
        except ValueError:
            raise ReportError("Select a notification.")

    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        recipient = require_user(cursor, data.get("actor_id"))
        sql = """
            UPDATE notification SET read_at = IF(%s, COALESCE(read_at, UTC_TIMESTAMP(6)), NULL)
            WHERE recipient_id = %s AND status = 'sent'
        """
        params = (data["read"], recipient)
        if target:
            sql += " AND notification_id = %s"
            params += (target,)
        cursor.execute(sql, params)
        connection.commit()
