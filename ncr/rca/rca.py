import json
from ncr.config import connect_db
from ncr.exceptions import InvalidTransitionError
from ncr.lifecycle.transitions import change_status, get_ncr_for_update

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