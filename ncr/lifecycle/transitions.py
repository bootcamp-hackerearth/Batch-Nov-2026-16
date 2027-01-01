from ncr.config import connect_db
from ncr.lifecycle.closure import verify_closure
from ncr.exceptions import InvalidTransitionError, NCRNotFoundError

ALLOWED = {
    "open": ["contained"],
    "contained": ["investigating"],
    "investigating": ["capa_open"],
    "capa_open": ["verifying"],
    "verifying": ["closed", "investigating"],
    "closed": [],
}

def validate_transition(current_status, new_status):
    if new_status not in ALLOWED.get(current_status, []):
        raise InvalidTransitionError(f"Cannot move from {current_status} to {new_status}.")

def get_ncr_for_update(cursor, ncr_id):
    # Lock the NCR until the action, status and audit entry are committed together.
    cursor.execute("""
        SELECT ncr_id, item_id, status, severity, detected_at, detected_by, UTC_TIMESTAMP(6) AS recorded_at
        FROM ncr WHERE ncr_id = %s FOR UPDATE
    """, (ncr_id,))
    ncr = cursor.fetchone()

    if ncr is None:
        raise NCRNotFoundError("NCR not found.")
    return ncr

def change_status(cursor, ncr, new_status, actor, closing_note=None):
    # Open and already closed NCRs are state conflicts. For work in progress,
    # report the specific authorization or prerequisite failure before the state check.
    if new_status == "closed" and ncr["status"] not in ("open", "closed"):
        actor, actions = verify_closure(cursor, ncr, actor, closing_note)

    validate_transition(ncr["status"], new_status)
    if new_status == "closed":
        # All rows have been locked and checked. Keep the audit entries in the same transaction.
        for action in actions:
            if action["status"] == "verified":
                cursor.execute("UPDATE capa SET status = 'closed' WHERE capa_id = %s", (action["capa_id"],))
                log_capa_transition(cursor, {
                    "capa_id": action["capa_id"], "capa_status": "verified", "recorded_at": ncr["recorded_at"]
                }, "closed", actor)
        cursor.execute("""
            UPDATE ncr SET closing_note = %s, closed_by = %s, closed_at = %s WHERE ncr_id = %s
        """, (closing_note.strip(), actor, ncr["recorded_at"], ncr["ncr_id"]))

    cursor.execute("""
        INSERT INTO transition_log (entity, entity_id, from_status, to_status, actor, at)
        VALUES ('ncr', %s, %s, %s, %s, %s)
    """, (ncr["ncr_id"], ncr["status"], new_status, actor, ncr["recorded_at"]))
    cursor.execute(
        "UPDATE ncr SET status = %s WHERE ncr_id = %s",
        (new_status, ncr["ncr_id"]),
    )

def log_capa_transition(cursor, capa, new_status, actor):
    cursor.execute("""
        INSERT INTO transition_log (entity, entity_id, from_status, to_status, actor, at)
        VALUES ('capa', %s, %s, %s, %s, %s)
    """, (capa["capa_id"], capa["capa_status"], new_status, actor, capa["recorded_at"]))

def close_ncr(ncr_id, actor, note, db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)
        change_status(cursor, ncr, "closed", actor, note)
        connection.commit()