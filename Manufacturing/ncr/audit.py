
from ncr.models import TransitionLog


def record_transition(
    logs,
    entity,
    entity_id,
    from_status,
    to_status,
    actor
):
    """Create and store a transition log."""

    if not actor or not actor.strip():
        raise ValueError("Actor is required")

    log = TransitionLog(
        entity=entity,
        entity_id=entity_id,
        from_status=from_status,
        to_status=to_status,
        actor=actor
    )

    logs.append(log)

    return log


def get_entity_history(logs, entity_id):
    """Return all audit records for a particular entity."""

    return [
        log for log in logs
        if log.entity_id == entity_id
    ]
