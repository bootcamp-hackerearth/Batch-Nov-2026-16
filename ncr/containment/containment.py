from datetime import timedelta
from ncr.config import CRITICAL_CONTAINMENT_HOURS, MAJOR_CONTAINMENT_HOURS, connect_db
from ncr.lifecycle.transitions import change_status, get_ncr_for_update

def validate_containment(data):
    if not isinstance(data, dict):
        return "Expected a JSON object."
    for field in ("action", "owner"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            return f"{field} must be a non-empty string."
    if not isinstance(data.get("lot_hold"), bool):
        return "lot_hold must be a boolean."
    return None

def record_containment(ncr_id, data, database_url):
    with connect_db(database_url) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)
        change_status(cursor, ncr, "contained")

        critical = ncr["severity"] == "critical"
        hours = CRITICAL_CONTAINMENT_HOURS if critical else MAJOR_CONTAINMENT_HOURS
        deadline = ncr["detected_at"] + timedelta(hours=hours)
        done_at = ncr["recorded_at"]
        lot_hold = critical or data["lot_hold"]

        cursor.execute("""
            INSERT INTO containment (ncr_id, action, owner, done_at, lot_hold)
            VALUES (%s, %s, %s, %s, %s)
        """, (ncr_id, data["action"].strip(), data["owner"].strip(), done_at, lot_hold))
        connection.commit()

    # Late containment is still completed and can be reported using done_at.
    return done_at > deadline
