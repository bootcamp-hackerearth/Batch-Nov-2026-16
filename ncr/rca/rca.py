from datetime import datetime, timezone
from ncr.models import RCA,Method,RootCauseCategory,NCR,Role,Status
from ncr.exceptions import DomainError

def add_rca(
    ncr: NCR,
    method: Method,
    problem_statement: str,
    cause_chain: list[str],
    root_cause_category: RootCauseCategory,
    approved_by: str,
    approver_role: Role,
) -> RCA:
    """
    Create and approve an RCA for an NCR (F-03).
    """

    if ncr.status != Status.INVESTIGATING:
        raise DomainError("RCA can only be created during investigation")

    if not problem_statement.strip():
        raise ValueError("Problem statement cannot be empty")

    if not approved_by.strip():
        raise ValueError("Approver cannot be empty")

    if not isinstance(approver_role, Role):
        raise ValueError("Invalid approver role")

    if approver_role != Role.QUALITY_ENGINEER:
        raise DomainError("Only a Quality Engineer can approve an RCA")

    if approved_by.strip().casefold() == ncr.detected_by.strip().casefold():
        raise DomainError(
            "RCA approver cannot be the person who detected the NCR"
        )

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