from ncr.exceptions import AppError, InvalidTransitionError, NCRNotFoundError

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
        SELECT ncr_id, status, severity, detected_at, detected_by, UTC_TIMESTAMP(6) AS recorded_at
        FROM ncr WHERE ncr_id = %s FOR UPDATE
    """, (ncr_id,))
    ncr = cursor.fetchone()
    if ncr is None:
        raise NCRNotFoundError("NCR not found.")
    return ncr

def change_status(cursor, ncr, new_status, actor="ncr-service"):
    validate_transition(ncr["status"], new_status)

    # The closure workflow must verify R-06 before an NCR can be closed.
    if new_status == "closed":
        error = AppError("NCR closure requirements have not been verified.")
        error.status_code = 422
        raise error

    cursor.execute("""
        INSERT INTO transition_log (entity, entity_id, from_status, to_status, actor, at)
        VALUES ('ncr', %s, %s, %s, %s, %s)
    """, (ncr["ncr_id"], ncr["status"], new_status, actor, ncr["recorded_at"]))
    cursor.execute(
        "UPDATE ncr SET status = %s WHERE ncr_id = %s",
        (new_status, ncr["ncr_id"]),
    )

def log_capa_transition(cursor, capa, new_status, actor="ncr-service"):
    cursor.execute("""
        INSERT INTO transition_log (entity, entity_id, from_status, to_status, actor, at)
        VALUES ('capa', %s, %s, %s, %s, %s)
    """, (capa["capa_id"], capa["capa_status"], new_status, actor, capa["recorded_at"]))