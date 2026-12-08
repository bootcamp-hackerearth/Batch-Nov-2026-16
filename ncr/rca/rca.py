from datetime import datetime, timezone
from ncr.models import RCA, Method, NCR, Role, Status,RootCauseCategory
from ncr.exceptions import DomainError, ValidationError

FIVE_WHY_MIN_CAUSES = 3

def validate_approved_rca(rca: RCA) -> None:
    """Check that an approved RCA still has valid fields, including when it comes from an older
    save.
    A 5-Why analysis needs at least three causes.
    """
    rca.__post_init__()
    if rca.method == Method.FIVE_WHY and len(rca.cause_chain) < FIVE_WHY_MIN_CAUSES:
        raise ValidationError(f"5-Why requires at least {FIVE_WHY_MIN_CAUSES} cause levels")

def add_rca(
    ncr: NCR,
    method: Method,
    problem_statement: str,
    cause_chain: list[str],
    root_cause_category: RootCauseCategory,
    approved_by: str,
    approver_role: Role,
) -> RCA:
    """Create and approve an RCA for an NCR under investigation.
    A Quality Engineer other than the person who detected the issue must approve it.
    The saved cause list gets its own copy.
    """

    if ncr.status != Status.INVESTIGATING:
        raise DomainError("RCA can only be created during investigation")

    if not isinstance(approver_role, Role):
        raise ValidationError("Invalid approver role")

    if approver_role != Role.QUALITY_ENGINEER:
        raise DomainError("Only a Quality Engineer can approve an RCA")

    rca = RCA(
        ncr_id=ncr.ncr_id,
        method=method,
        problem_statement=problem_statement,
        cause_chain=cause_chain,
        root_cause_category=root_cause_category,
        approved_by=approved_by,
        approved_at=datetime.now(timezone.utc),
    )

    if approved_by.strip().casefold() == ncr.detected_by.strip().casefold():
        raise DomainError("RCA approver cannot be the person who detected the NCR")

    validate_approved_rca(rca)

    rca.cause_chain = cause_chain.copy()
    return rca
