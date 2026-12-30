from ncr.capa.capa import get_capa_for_update, validate_evidence
from ncr.config import connect_db
from ncr.exceptions import ActorError, CAPAConflictError, CAPAValidationError
from ncr.lifecycle.transitions import change_status, log_capa_transition
from ncr.repeats.detect import refresh_repeats
from ncr.users import require_user

def record_effectiveness(capa_id, data, db_name):
    evidence = validate_evidence(data)
    result = data.get("result")

    if result not in ("effective", "not_effective"):
        raise CAPAValidationError("result must be effective or not_effective.")

    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        capa = get_capa_for_update(cursor, capa_id)

        if capa["capa_status"] != "implemented" or capa["status"] != "verifying":
            raise CAPAConflictError("CAPA must be implemented and the NCR must be verifying.")
        
        check_due = capa["effectiveness_check_due"]
        if check_due is None or capa["recorded_at"].date() < check_due:
            raise CAPAConflictError("The effectiveness check date has not been reached.")

        actor = require_user(cursor, data.get("actor_id"))
        if actor != capa["owner"]:
            raise ActorError("Only the assigned CAPA owner can record effectiveness.")
        
        status = "verified" if result == "effective" else "in_progress"
        cursor.execute("""
            UPDATE capa SET status = %s, effectiveness_result = %s,
                implementation_evidence_ref = evidence_ref, evidence_ref = %s,
                verified_by = %s, verified_at = %s
            WHERE capa_id = %s
        """, (status, result, evidence, actor, capa["recorded_at"], capa_id))

        log_capa_transition(cursor, capa, status, actor)

        if result == "not_effective":
            # The old approval must not authorize more work after a failed check.
            cursor.execute("""
                UPDATE rca SET status = 'needs_revision', approved_by = NULL, approved_at = NULL
                WHERE ncr_id = %s
            """, (capa["ncr_id"],))
            change_status(cursor, capa, "investigating", actor)
            refresh_repeats(cursor, capa["item_id"])

        connection.commit()
        
    return status
