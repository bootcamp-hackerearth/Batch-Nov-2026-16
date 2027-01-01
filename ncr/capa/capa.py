from datetime import date, datetime, timedelta, timezone
from uuid import uuid4
from ncr.config import CORRECTIVE_DUE_DAYS, EFFECTIVENESS_DAYS, PREVENTIVE_DUE_DAYS, connect_db
from ncr.exceptions import CAPAConflictError, CAPANotFoundError, CAPAValidationError
from ncr.lifecycle.transitions import change_status, get_ncr_for_update, log_capa_transition
from ncr.rca.rca import get_rca_approval
from ncr.users import require_user

def validate_capa(data):
    if not isinstance(data, dict):
        return "Expected a JSON object."
    
    if data.get("type") not in ("corrective", "preventive"):
        return "Invalid CAPA type."
    
    for field in ("action", "owner"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            return f"{field} must be a non-empty string."
        
    try:
        due_date = date.fromisoformat(data.get("due_date"))
    except (TypeError, ValueError):
        due_date = None

    if due_date is None or due_date.isoformat() != data["due_date"]:
        return "due_date must be a valid date in YYYY-MM-DD format."
    
    return None

def validate_due_date(capa_type, due_date, approved_at):
    approval_date = approved_at.date()
    days = CORRECTIVE_DUE_DAYS if capa_type == "corrective" else PREVENTIVE_DUE_DAYS

    if due_date < approval_date:
        raise CAPAValidationError("due_date cannot be before RCA approval.")
    
    if due_date > approval_date + timedelta(days=days):
        raise CAPAValidationError(f"due_date must be within {days} days of RCA approval.")

def add_capa(ncr_id, data, db_name):
    due_date = date.fromisoformat(data["due_date"])

    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)
        rca = get_rca_approval(cursor, ncr_id)

        if rca is None or rca["approved_at"] is None or rca["status"] != "approved":
            raise CAPAValidationError("An approved RCA is required before adding a CAPA.", "RCA_NOT_APPROVED")
        
        validate_due_date(data["type"], due_date, rca["approved_at"])

        if due_date < ncr["recorded_at"].date():
            raise CAPAValidationError("due_date cannot be in the past (UTC).")

        owner = require_user(cursor, data["owner"])
        actor = require_user(cursor, data.get("actor_id"))
        # Only the first CAPA changes the NCR status.
        if ncr["status"] != "capa_open":
            change_status(cursor, ncr, "capa_open", actor)

        capa_id = uuid4()
        values = (
            capa_id.hex, ncr_id, data["type"], data["action"].strip(),
            owner, due_date,
        )
        cursor.execute("""
            INSERT INTO capa (capa_id, ncr_id, type, action, owner, due_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, values)
        connection.commit()
    return capa_id

def get_capa_for_update(cursor, capa_id):
    # Lock both records so two CAPAs cannot independently advance the same NCR.
    # Keep ncr.status as "status" for the existing change_status() function.
    cursor.execute("""
        SELECT capa.capa_id, capa.status AS capa_status, capa.effectiveness_check_due, capa.owner,
               ncr.ncr_id, ncr.item_id, ncr.status, UTC_TIMESTAMP(6) AS recorded_at
        FROM capa JOIN ncr ON ncr.ncr_id = capa.ncr_id
        WHERE capa.capa_id = %s FOR UPDATE
    """, (capa_id,))

    capa = cursor.fetchone()

    if capa is None:
        raise CAPANotFoundError("CAPA not found.")
    return capa

def validate_evidence(data):
    if not isinstance(data, dict):
        raise CAPAValidationError("Expected a JSON object.")
    
    evidence = data.get("evidence_ref")
    if not isinstance(evidence, str) or not evidence.strip():
        raise CAPAValidationError("evidence_ref must be a non-empty string.")
    
    return evidence.strip()

def parse_implemented_at(value):
    try:
        implemented_at = datetime.fromisoformat(value)
        if implemented_at.tzinfo is not None:
            implemented_at = implemented_at.astimezone(timezone.utc).replace(tzinfo=None)
    except (TypeError, ValueError, OverflowError):
        raise CAPAValidationError("implemented_at must be a valid ISO timestamp.")

    # MySQL must be able to store both the timestamp and its generated check date.
    latest_date = date.max - timedelta(days=EFFECTIVENESS_DAYS)
    if implemented_at.year < 1000 or implemented_at.date() > latest_date:
        raise CAPAValidationError("implemented_at is outside the supported range.")
    
    return implemented_at

def implement_capa(capa_id, data, db_name):
    evidence = validate_evidence(data)
    supplied = parse_implemented_at(data["implemented_at"]) if "implemented_at" in data else None

    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        capa = get_capa_for_update(cursor, capa_id)
        if capa["capa_status"] not in ("open", "in_progress"):
            raise CAPAConflictError("CAPA must be open or in_progress to mark it implemented.")
        if capa["status"] != "capa_open":
            raise CAPAConflictError("The NCR must be in capa_open to implement a CAPA.")

        rca = get_rca_approval(cursor, capa["ncr_id"])
        if not rca or rca["status"] != "approved" or not rca["approved_at"]:
            raise CAPAValidationError("An approved RCA is required.", "RCA_NOT_APPROVED")
        # Older clients send a timestamp. Only the database clock starts the 90-day period.
        implemented_at = capa["recorded_at"]
        if (rca["approved_at"] > implemented_at or
                supplied and (supplied.date() != implemented_at.date() or
                              not rca["approved_at"] <= supplied <= implemented_at)):
            raise CAPAValidationError("implemented_at must be today (UTC), after approval and no later than now.")
        
        actor = require_user(cursor, data.get("actor_id"))
        cursor.execute("""
            UPDATE capa SET status = 'implemented', implemented_at = %s,
                evidence_ref = %s, implementation_evidence_ref = NULL,
                effectiveness_result = NULL, verified_by = NULL, verified_at = NULL
            WHERE capa_id = %s
        """, (implemented_at, evidence, capa_id))
        log_capa_transition(cursor, capa, "implemented", actor)

        cursor.execute("SELECT effectiveness_check_due FROM capa WHERE capa_id = %s", (capa_id,))
        check_due = cursor.fetchone()["effectiveness_check_due"]
        cursor.execute("""
            SELECT capa_id FROM capa
            WHERE ncr_id = %s AND status IN ('open', 'in_progress') LIMIT 1
        """, (capa["ncr_id"],))
        if cursor.fetchone() is None:
            change_status(cursor, capa, "verifying", actor)
        connection.commit()
        
    return check_due
