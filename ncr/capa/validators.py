
from datetime import timedelta


def validate_due_date(capa_type, rca_approved_at, due_date):

    capa_type = capa_type.lower()

    if capa_type == "corrective":
        max_days = 30

    elif capa_type == "preventive":
        max_days = 60

    else:
        raise ValueError("Invalid CAPA type")

    # Due date cannot be before RCA approval
    if due_date < rca_approved_at:
        raise ValueError("Due date cannot be before RCA approval")

    # Calculate maximum allowed due date
    max_due_date = rca_approved_at + timedelta(days=max_days)

    if due_date > max_due_date:
        raise ValueError(
            f"{capa_type.capitalize()} action must be completed "
            f"within {max_days} days after RCA approval"
        )

    return True
