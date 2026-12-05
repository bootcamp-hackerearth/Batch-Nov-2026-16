from datetime import datetime, timedelta
def validate_containment(data):

    # Check required fields
    required_fields = [
        "action_text",
        "owner",
        "done_at",
        "lot_hold"
    ]

    for field in required_fields:
        if field not in data or data[field] is None or data[field] == "":
            raise ValueError(f"{field} is required")

    # Check lot hold status
    if not isinstance(data["lot_hold"], bool):
        raise ValueError("lot_hold must be True or False")

    return True


def validate_containment_deadline(severity, detected_at, done_at):

    severity = severity.lower()

    if severity == "critical":
        max_hours = 24

    elif severity in ["major", "minor"]:
        max_hours = 72

    else:
        raise ValueError("Invalid severity")

    detected_at = datetime.fromisoformat(detected_at)
    done_at = datetime.fromisoformat(done_at)

    deadline = detected_at + timedelta(hours=max_hours)

    if done_at > deadline:
        raise ValueError("Containment deadline exceeded")

    if done_at < detected_at:
       raise ValueError("Containment cannot be completed before NCR detection")

    return True

def create_containment(data, severity, detected_at):

    # Validate containment details
    validate_containment(data)

    # Validate containment deadline
    validate_containment_deadline(
        severity,
        detected_at,
        data["done_at"]
    )

    print("Containment recorded successfully.")

    return data