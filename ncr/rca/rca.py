import json
from ncr.config import connect_db
from ncr.exceptions import InvalidTransitionError, RCAApprovalError, RCAConflictError
from ncr.lifecycle.transitions import change_status, get_ncr_for_update
from ncr.repeats.detect import refresh_repeats
from ncr.users import require_user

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

def save_rca(ncr_id, data, db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)

        if ncr["status"] not in ("contained", "investigating"):
            raise InvalidTransitionError("Contain the NCR before saving an RCA.")

        author = require_user(cursor, data.get("actor_id"))
        values = (
            data["method"], data["problem_statement"].strip(), json.dumps(data["cause_chain"]),
            data["root_cause_category"], author, ncr["recorded_at"], ncr_id,
        )

        if ncr["status"] == "investigating":
            # Reopening already moved the NCR to investigating. Replace only the failed analysis.
            cursor.execute("""
                UPDATE rca SET method = %s, problem_statement = %s, cause_chain = %s,
                    root_cause_category = %s, created_by = %s, created_at = %s, status = 'pending',
                    approved_by = NULL, approved_at = NULL
                WHERE ncr_id = %s AND status = 'needs_revision'""", values)

            if cursor.rowcount != 1:
                raise RCAConflictError("An RCA already exists for this NCR.")
        else:
            change_status(cursor, ncr, "investigating", author)
            cursor.execute("""
                INSERT INTO rca (method, problem_statement, cause_chain, root_cause_category,
                                 created_by, created_at, ncr_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)""", values)
        refresh_repeats(cursor, ncr["item_id"])

        connection.commit()

def validate_rca_approval(data):
    if not isinstance(data, dict):
        return "Expected a JSON object."
    
    approver_id = data.get("approver_id")

    if not isinstance(approver_id, str) or not approver_id.strip():
        return "approver_id must be a non-empty string."
    
    return None

def get_rca_approval(cursor, ncr_id):
    cursor.execute("SELECT approved_at, status FROM rca WHERE ncr_id = %s FOR UPDATE", (ncr_id,))
    return cursor.fetchone()

def approve_rca(ncr_id, data, db_name):
    approver_id = data["approver_id"].strip()
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        ncr = get_ncr_for_update(cursor, ncr_id)
        rca = get_rca_approval(cursor, ncr_id)

        if rca is None:
            raise RCAConflictError("No RCA exists for this NCR.")
        approver_id = require_user(cursor, approver_id, "quality_engineer")

        if approver_id.casefold() == ncr["detected_by"].strip().casefold():
            raise RCAApprovalError("The NCR creator cannot approve the RCA.")
        
        if rca["status"] == "needs_revision":
            raise RCAConflictError("Save a new RCA before approving it.")
        
        if rca["approved_at"] is not None:
            raise RCAConflictError("RCA is already approved.")
        
        if ncr["status"] != "investigating":
            raise RCAConflictError("The NCR must be investigating for RCA approval.")

        cursor.execute("""
            UPDATE rca SET status = 'approved', approved_by = %s, approved_at = UTC_TIMESTAMP(6)
            WHERE ncr_id = %s""", (approver_id, ncr_id))
        # A failed CAPA can be implemented again once its replacement RCA is approved.
        cursor.execute("""
            SELECT capa_id FROM capa WHERE ncr_id = %s AND status = 'in_progress'
                AND effectiveness_result = 'not_effective' LIMIT 1""", (ncr_id,))
        
        if cursor.fetchone():
            change_status(cursor, ncr, "capa_open", approver_id)
            ncr["status"] = "capa_open"

        connection.commit()

    return ncr["status"]