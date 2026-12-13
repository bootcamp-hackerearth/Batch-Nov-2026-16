import json
from ncr.config import connect_db
from ncr.exceptions import InvalidTransitionError, RCAApprovalError, RCAConflictError
from ncr.lifecycle.transitions import change_status, get_ncr_for_update
from ncr.models import USERS

def validate_rca(data):
    if not isinstance(data, dict):
        return "Expected a JSON object."
    if data.get("method") not in ("5why", "fishbone"):
        return "Invalid RCA method."

    problem = data.get("problem_statement")
    if not isinstance(problem, str) or not problem.strip():
        return "problem_statement must be a non-empty string."

    chain = data.get("cause_chain")
    if not isinstance(chain, list):
        return "cause_chain must be a list."
    if data["method"] == "5why" and len(chain) < 3:
        return "cause_chain must have at least 3 levels for 5why."
    if not chain or any(not isinstance(cause, str) or not cause.strip() for cause in chain):
        return "cause_chain must contain non-empty strings."

    categories = ("man", "machine", "material", "method", "measurement", "environment")
    if data.get("root_cause_category") not in categories:
        return "Invalid root_cause_category."
    return None

def save_rca(ncr_id, data, database_url):
    with connect_db(database_url) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)
        if ncr["status"] == "verifying":
            raise InvalidTransitionError("Only an ineffective CAPA can reopen an NCR.")
        change_status(cursor, ncr, "investigating")

        values = (
            ncr_id,
            data["method"],
            data["problem_statement"].strip(),
            json.dumps(data["cause_chain"]),
            data["root_cause_category"],
        )
        cursor.execute("""
            INSERT INTO rca (ncr_id, method, problem_statement, cause_chain, root_cause_category)
            VALUES (%s, %s, %s, %s, %s)
        """, values)
        connection.commit()

def validate_rca_approval(data):
    if not isinstance(data, dict):
        return "Expected a JSON object."
    approver_id = data.get("approver_id")
    if not isinstance(approver_id, str) or not approver_id.strip():
        return "approver_id must be a non-empty string."
    return None

def get_rca_approval(cursor, ncr_id):
    cursor.execute("SELECT approved_at FROM rca WHERE ncr_id = %s FOR UPDATE", (ncr_id,))
    return cursor.fetchone()

def approve_rca(ncr_id, data, database_url):
    approver_id = data["approver_id"].strip()
    with connect_db(database_url) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)
        rca = get_rca_approval(cursor, ncr_id)
        if rca is None:
            raise RCAConflictError("No RCA exists for this NCR.")
        if approver_id.casefold() == ncr["detected_by"].strip().casefold():
            raise RCAApprovalError("The NCR creator cannot approve the RCA.")
        if USERS.get(approver_id) != "quality_engineer":
            raise RCAApprovalError("Only a quality engineer can approve the RCA.")
        if rca["approved_at"] is not None:
            raise RCAConflictError("RCA is already approved.")
        if ncr["status"] != "investigating":
            raise RCAConflictError("The NCR must be investigating for RCA approval.")

        cursor.execute("""
            UPDATE rca SET approved_by = %s, approved_at = UTC_TIMESTAMP(6)
            WHERE ncr_id = %s
        """, (approver_id, ncr_id))
        connection.commit()
    return ncr["status"]