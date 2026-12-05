from datetime import datetime, timezone
from uuid import uuid4
import pytest
from ncr.lifecycle.closure import ClosureFacts,failed_closure_conditions,build_closure_facts
from ncr.lifecycle.transitions import transition_ncr
from ncr.models import Entity,Status,EffectivenessResult,Severity,Role,CapaStatus
from ncr.containment.containment import add_containment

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
    containment = add_containment(
        ncr=sample_ncr,
        action="Isolated the affected lot",
        owner="Quality Engineer",
        done_at=datetime.now(timezone.utc),
    )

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
            containment=containment,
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

def test_failed_closure_conditions_returns_all_failures():
    facts = ClosureFacts(
        containment_done=False,
        rca_approved=False,
        all_capas_effective=False,
        closing_note_entered=False,
        actor_is_quality_manager=False,
    )

    failures = failed_closure_conditions(facts)

    assert failures == [
        "containment not done",
        "RCA not approved",
        "CAPAs not all verified effective",
        "closing note missing",
        "actor is not the quality manager",
    ]

def test_build_closure_facts_with_missing_records(sample_ncr):
    facts = build_closure_facts(
        ncr_id=sample_ncr.ncr_id,
        containment=None,
        rca=None,
        capas=[],
        closing_note="   ",
        actor_role=Role.PRODUCTION_ENGINEER,
    )

    assert facts.containment_done is False
    assert facts.rca_approved is False
    assert facts.all_capas_effective is False
    assert facts.closing_note_entered is False
    assert facts.actor_is_quality_manager is False

def test_build_closure_facts_with_completed_records(
    sample_rca,
    sample_capa,
    sample_ncr,
):
    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
        done_at=datetime.now(timezone.utc),
    )

    # Associate the sample records with the same NCR.
    sample_rca.ncr_id = sample_ncr.ncr_id
    sample_capa.ncr_id = sample_ncr.ncr_id

    sample_capa.status = CapaStatus.VERIFIED
    sample_capa.effectiveness_result = EffectivenessResult.EFFECTIVE

    facts = build_closure_facts(
        ncr_id=sample_ncr.ncr_id,
        containment=containment,
        rca=sample_rca,
        capas=[sample_capa],
        closing_note="Corrective action verified",
        actor_role=Role.QUALITY_MANAGER,
    )

    assert facts.containment_done is True
    assert facts.rca_approved is True
    assert facts.all_capas_effective is True
    assert facts.closing_note_entered is True
    assert facts.actor_is_quality_manager is True

def test_build_closure_facts_with_ineffective_capa(
    sample_capa,
    sample_ncr,
):
    sample_capa.ncr_id = sample_ncr.ncr_id
    sample_capa.status = CapaStatus.IN_PROGRESS
    sample_capa.effectiveness_result = EffectivenessResult.NOT_EFFECTIVE

    facts = build_closure_facts(
        ncr_id=sample_ncr.ncr_id,
        containment=None,
        rca=None,
        capas=[sample_capa],
        closing_note=None,
        actor_role=Role.PRODUCTION_ENGINEER,
    )

    assert facts.all_capas_effective is False

def test_build_closure_facts_rejects_capa_not_verified(
    sample_capa,
    sample_ncr,
):
    sample_capa.ncr_id = sample_ncr.ncr_id
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_result = EffectivenessResult.EFFECTIVE

    facts = build_closure_facts(
        ncr_id=sample_ncr.ncr_id,
        containment=None,
        rca=None,
        capas=[sample_capa],
        closing_note="Verified",
        actor_role=Role.QUALITY_MANAGER,
    )

    assert facts.all_capas_effective is False

def test_build_closure_facts_rejects_capa_belonging_to_another_ncr(
    sample_capa,
    sample_ncr,
):
    sample_capa.ncr_id = uuid4()
    sample_capa.status = CapaStatus.VERIFIED
    sample_capa.effectiveness_result = EffectivenessResult.EFFECTIVE

    facts = build_closure_facts(
        ncr_id=sample_ncr.ncr_id,
        containment=None,
        rca=None,
        capas=[sample_capa],
        closing_note="Verified",
        actor_role=Role.QUALITY_MANAGER,
    )

    assert facts.all_capas_effective is False

def test_build_closure_facts_rejects_rca_belonging_to_another_ncr(
    sample_rca,
    sample_ncr,
):
    sample_rca.ncr_id = uuid4()

    facts = build_closure_facts(
        ncr_id=sample_ncr.ncr_id,
        containment=None,
        rca=sample_rca,
        capas=[],
        closing_note="Verified",
        actor_role=Role.QUALITY_MANAGER,
    )

    assert facts.rca_approved is False

def test_build_closure_facts_rejects_rca_without_approver(
    sample_rca,
    sample_ncr,
):
    sample_rca.ncr_id = sample_ncr.ncr_id
    sample_rca.approved_by = " "

    facts = build_closure_facts(
        ncr_id=sample_ncr.ncr_id,
        containment=None,
        rca=sample_rca,
        capas=[],
        closing_note="Verified",
        actor_role=Role.QUALITY_MANAGER,
    )

    assert facts.rca_approved is False

def test_build_closure_facts_rejects_containment_from_another_ncr(
    sample_ncr,
):
    containment = add_containment(
        ncr=sample_ncr,
        action="Isolate affected material",
        owner="Quality Engineer",
        done_at=datetime.now(timezone.utc),
    )

    containment.ncr_id = uuid4()

    facts = build_closure_facts(
        ncr_id=sample_ncr.ncr_id,
        containment=containment,
        rca=None,
        capas=[],
        closing_note="Verified",
        actor_role=Role.QUALITY_MANAGER,
    )

    assert facts.containment_done is False

def test_transition_to_contained_requires_valid_containment(
    sample_ncr,
    audit_log,
):
    result = transition_ncr(
        ncr=sample_ncr,
        target=Status.CONTAINED,
        actor="Quality Engineer",
        audit_log=audit_log,
        containment=None,
    )

    assert result == 422
    assert sample_ncr.status == Status.OPEN
    assert audit_log.entries() == []

def test_transition_rejects_empty_actor(sample_ncr, audit_log):
    with pytest.raises(ValueError, match="actor cannot be empty"):
        transition_ncr(
            ncr=sample_ncr,
            target=Status.CONTAINED,
            actor=" ",
            audit_log=audit_log,
        )

    assert sample_ncr.status == Status.OPEN
    assert audit_log.entries() == []

def test_critical_ncr_cannot_be_contained_without_lot_hold(
    sample_ncr,
    audit_log,
):
    sample_ncr.severity = Severity.CRITICAL

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolated affected material",
        owner="Quality Engineer",
        done_at=datetime.now(timezone.utc),
        lot_hold=False,
    )

    containment.lot_hold = False

    result = transition_ncr(
        ncr=sample_ncr,
        target=Status.CONTAINED,
        actor="Quality Engineer",
        audit_log=audit_log,
        containment=containment,
    )

    assert result == 422
    assert sample_ncr.status == Status.OPEN
    assert audit_log.entries() == []

def test_critical_ncr_can_transition_after_containment_without_repassing_record(
    sample_ncr,
    audit_log,
):
    sample_ncr.severity = Severity.CRITICAL
    sample_ncr.status = Status.CONTAINED

    result = transition_ncr(
        ncr=sample_ncr,
        target=Status.INVESTIGATING,
        actor="Quality Engineer",
        audit_log=audit_log,
    )

    assert result is None
    assert sample_ncr.status == Status.INVESTIGATING
    assert len(audit_log.entries()) == 1