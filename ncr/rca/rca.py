from datetime import datetime, timezone
from ncr.models import RCA, Method, RootCauseCategory, NCR
from ncr.exceptions import DomainError

def add_rca(
    ncr:NCR,
    method: Method,
    problem_statement: str,
    cause_chain: list[str],
    root_cause_category: RootCauseCategory,
    approved_by: str,
) -> RCA:
    """
    Create and approve an RCA for an NCR (F-03).
    Checks the problem statement, approver, cause chain (at least 3 levels
    for 5-why) and returns the RCA object.
    """
    if not problem_statement.strip():
        raise ValueError("Problem statement cannot be empty")

    if not approved_by.strip():
        raise ValueError("Approver cannot be empty")

    if approved_by.strip().casefold() == ncr.detected_by.strip().casefold():
        raise DomainError("RCA approver cannot be the person who detected the NCR") #ncr raiser cannot be the approver : R-03

    if method not in (Method.FIVE_WHY, Method.FISHBONE):
        raise ValueError("Invalid RCA method")

    if not cause_chain:
        raise ValueError("Cause chain cannot be empty")

    for cause in cause_chain:
        if not cause.strip():
            raise ValueError("Cause chain cannot contain empty entries")

    if method == Method.FIVE_WHY and len(cause_chain) < 3:
        raise ValueError("5-Why requires at least 3 cause levels")

    if not isinstance(root_cause_category, RootCauseCategory):
        raise ValueError("Invalid root cause category")

    return RCA(
        ncr_id=ncr.ncr_id,
        method=method,
        problem_statement=problem_statement,
        cause_chain=cause_chain,
        root_cause_category=root_cause_category,
        approved_by=approved_by,
        approved_at=datetime.now(timezone.utc),
    )