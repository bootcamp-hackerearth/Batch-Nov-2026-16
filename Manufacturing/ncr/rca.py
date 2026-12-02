
from datetime import datetime, timezone

from ncr.models import RCA


ALLOWED_METHODS = {"5why", "fishbone"}

ALLOWED_ROOT_CAUSE_CATEGORIES = {
    "man",
    "machine",
    "material",
    "method",
    "measurement",
    "environment",
}


def create_rca(
    ncr,
    method,
    problem_statement,
    cause_chain,
    root_cause_category,
    approved_by,
    approver_role,
):
    """Validate and create an approved Root Cause Analysis."""

    if method not in ALLOWED_METHODS:
        raise ValueError("Method must be 5why or fishbone")

    if not problem_statement or not problem_statement.strip():
        raise ValueError("Problem statement is required")

    if not cause_chain:
        raise ValueError("Cause chain is required")

    if method == "5why" and len(cause_chain) < 3:
        raise ValueError("5-Why analysis requires at least 3 levels")

    if root_cause_category not in ALLOWED_ROOT_CAUSE_CATEGORIES:
        raise ValueError("Invalid root cause category")

    if not approved_by or not approved_by.strip():
        raise ValueError("Approver is required")

    if approver_role != "quality_engineer":
        raise ValueError("Only a quality engineer can approve RCA")

    if approved_by == ncr.detected_by:
        raise ValueError("NCR raiser cannot approve their own RCA")

    if any(not cause or not cause.strip() for cause in cause_chain):
        raise ValueError("Cause chain entries cannot be empty")

    return RCA(
        ncr_id=ncr.ncr_id,
        method=method,
        problem_statement=problem_statement,
        cause_chain=cause_chain,
        root_cause_category=root_cause_category,
        approved_by=approved_by,
        approved_at=datetime.now(timezone.utc),
    )
