from datetime import date, timedelta
from uuid import uuid4
from ncr.config import CORRECTIVE_DUE_DAYS, PREVENTIVE_DUE_DAYS, connect_db
from ncr.exceptions import CAPAValidationError
from ncr.lifecycle.transitions import change_status, get_ncr_for_update
from ncr.rca.rca import get_rca_approval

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

def add_capa(ncr_id, data, database_url):
    due_date = date.fromisoformat(data["due_date"])
    with connect_db(database_url) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)
        rca = get_rca_approval(cursor, ncr_id)
        if rca is None or rca["approved_at"] is None:
            raise CAPAValidationError("An approved RCA is required before adding a CAPA.")
        validate_due_date(data["type"], due_date, rca["approved_at"])

        # Only the first CAPA changes the NCR status.
        if ncr["status"] != "capa_open":
            change_status(cursor, ncr, "capa_open")

        capa_id = uuid4()
        values = (
            capa_id.hex, ncr_id, data["type"], data["action"].strip(),
            data["owner"].strip(), due_date,
        )
        cursor.execute("""
            INSERT INTO capa (capa_id, ncr_id, type, action, owner, due_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, values)
        connection.commit()
    return capa_id