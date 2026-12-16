from datetime import timedelta
from ncr.config import CRITICAL_CONTAINMENT_HOURS, MAJOR_CONTAINMENT_HOURS
from ncr.notifications import notify_managers

def containment_due(severity, detected_at):
    hours = CRITICAL_CONTAINMENT_HOURS if severity == "critical" else MAJOR_CONTAINMENT_HOURS
    return detected_at + timedelta(hours=hours)

def hold_critical_lot(cursor, ncr_id, lot_id):
    # A hold protects the lot immediately. Containment still needs a person to complete it.
    cursor.execute("SELECT detected_at FROM ncr WHERE ncr_id = %s", (ncr_id,))
    due_at = containment_due("critical", cursor.fetchone()["detected_at"])
    cursor.execute("""
        INSERT INTO containment (ncr_id, action, owner, lot_hold, due_at)
        VALUES (%s, 'Automatic critical lot hold', 'ncr-service', TRUE, %s)
    """, (ncr_id, due_at))
    message = "Critical NCR raised. A lot hold has been recorded."
    if not lot_id:
        message += " Identify the affected lot immediately."
    notify_managers(cursor, "critical", ncr_id, message)