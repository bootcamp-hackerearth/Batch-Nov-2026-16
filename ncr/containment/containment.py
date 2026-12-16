from ncr.config import connect_db
from ncr.containment.hold import containment_due
from ncr.users import require_user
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

def record_containment(ncr_id, data, db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)
        owner = require_user(cursor, data["owner"])
        actor = require_user(cursor, data.get("actor_id"))
        change_status(cursor, ncr, "contained", actor)

        done_at = ncr["recorded_at"]
        deadline = containment_due(ncr["severity"], ncr["detected_at"])
        action = data["action"].strip()
        critical = ncr["severity"] == "critical"
        if critical:
            # Finish the original automatic hold without creating a second containment.
            cursor.execute("""
                UPDATE containment SET action = %s, owner = %s, done_at = %s, lot_hold = TRUE
                WHERE ncr_id = %s AND done_at IS NULL
            """, (action, owner, done_at, ncr_id))

        if not critical or cursor.rowcount == 0:
            cursor.execute("""
                INSERT INTO containment (ncr_id, action, owner, due_at, done_at, lot_hold)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (ncr_id, action, owner, deadline, done_at, critical or data["lot_hold"]))

        connection.commit()

    # A late action still counts as completed, even though the API flags it with 422.
    return done_at > deadline