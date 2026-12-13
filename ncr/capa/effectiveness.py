from ncr.capa.capa import get_capa_for_update, validate_evidence
from ncr.config import connect_db
from ncr.exceptions import CAPAConflictError, CAPAValidationError
from ncr.lifecycle.transitions import change_status, log_capa_transition

def record_effectiveness(capa_id, data, database_url):
    evidence = validate_evidence(data)
    result = data.get("result")
    if result not in ("effective", "not_effective"):
        raise CAPAValidationError("result must be effective or not_effective.")

    with connect_db(database_url) as connection, connection.cursor(dictionary=True) as cursor:
        capa = get_capa_for_update(cursor, capa_id)
        if capa["capa_status"] != "implemented" or capa["status"] != "verifying":
            raise CAPAConflictError("CAPA must be implemented and the NCR must be verifying.")
        check_due = capa["effectiveness_check_due"]
        if check_due is None or capa["recorded_at"].date() < check_due:
            raise CAPAConflictError("The effectiveness check date has not been reached.")

        status = "verified" if result == "effective" else "in_progress"
        cursor.execute("""
            UPDATE capa SET status = %s, effectiveness_result = %s, evidence_ref = %s
            WHERE capa_id = %s
        """, (status, result, evidence, capa_id))
        log_capa_transition(cursor, capa, status)
        if result == "not_effective":
            change_status(cursor, capa, "investigating")
        connection.commit()
    return status