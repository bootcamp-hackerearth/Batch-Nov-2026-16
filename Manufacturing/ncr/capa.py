
from datetime import date, timedelta, datetime, timezone

from config import (
    CORRECTIVE_DUE_DAYS,
    PREVENTIVE_DUE_DAYS,
    EFFECTIVENESS_DAYS,
)

from ncr.models import CAPA


ALLOWED_CAPA_TYPES = {"corrective", "preventive"}


def create_capa(ncr, action_type, action, owner):
    """Create a corrective or preventive action."""

    if action_type not in ALLOWED_CAPA_TYPES:
        raise ValueError("CAPA type must be corrective or preventive")

    if not action or not action.strip():
        raise ValueError("CAPA action is required")

    if not owner or not owner.strip():
        raise ValueError("CAPA owner is required")

    if action_type == "corrective":
        due_days = CORRECTIVE_DUE_DAYS
    else:
        due_days = PREVENTIVE_DUE_DAYS

    due_date = date.today() + timedelta(days=due_days)

    return CAPA(
        ncr_id=ncr.ncr_id,
        action_type=action_type,
        action=action,
        owner=owner,
        due_date=due_date,
    )


def mark_capa_implemented(capa):
    """Mark CAPA as implemented and set effectiveness check date."""

    capa.status = "implemented"
    capa.implemented_at = datetime.now(timezone.utc)

    capa.effectiveness_check_due = (
        date.today() + timedelta(days=EFFECTIVENESS_DAYS)
    )

    return capa
