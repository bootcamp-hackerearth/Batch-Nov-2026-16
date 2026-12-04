from ncr.lifecycle.closure import ClosureFacts
from ncr.lifecycle.transitions import transition_ncr
from ncr.models import Entity, Status

def test_invalid_direct_transition_to_closed_returns_409(
    sample_ncr,
    audit_log,
):
    result = transition_ncr(
        ncr=sample_ncr,
        target=Status.CLOSED,
        actor="Quality Manager",
        audit_log=audit_log,
    )

    assert result == 409
    assert sample_ncr.status == Status.OPEN
    assert audit_log.entries() == []

def test_closure_is_rejected_when_a_capa_is_not_effective(
    sample_ncr,
    audit_log,
):
    sample_ncr.status = Status.VERIFYING

    closure = ClosureFacts(
        containment_done=True,
        rca_approved=True,
        all_capas_effective=False,
        closing_note_entered=True,
        actor_is_quality_manager=True,
    )

    result = transition_ncr(
        ncr=sample_ncr,
        target=Status.CLOSED,
        actor="Quality Manager",
        audit_log=audit_log,
        closure=closure,
    )

    assert result == 422
    assert sample_ncr.status == Status.VERIFYING
    assert audit_log.entries() == []

def test_complete_ncr_lifecycle_and_audit_trail(
    sample_ncr,
    audit_log,
):
    transitions = [
        Status.CONTAINED,
        Status.INVESTIGATING,
        Status.CAPA_OPEN,
        Status.VERIFYING,
    ]

    for target in transitions:
        result = transition_ncr(
            ncr=sample_ncr,
            target=target,
            actor="Quality Engineer",
            audit_log=audit_log,
        )

        assert result is None
        assert sample_ncr.status == target

    closure = ClosureFacts(
        containment_done=True,
        rca_approved=True,
        all_capas_effective=True,
        closing_note_entered=True,
        actor_is_quality_manager=True,
    )

    result = transition_ncr(
        ncr=sample_ncr,
        target=Status.CLOSED,
        actor="Quality Manager",
        audit_log=audit_log,
        closure=closure,
    )

    assert result is None
    assert sample_ncr.status == Status.CLOSED

    entries = audit_log.entries()

    assert len(entries) == 5
    assert [entry.from_status for entry in entries] == [
        "open",
        "contained",
        "investigating",
        "capa_open",
        "verifying",
    ]
    assert [entry.to_status for entry in entries] == [
        "contained",
        "investigating",
        "capa_open",
        "verifying",
        "closed",
    ]
    assert all(entry.entity == Entity.NCR for entry in entries)