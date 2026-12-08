from dataclasses import replace
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import pytest
from ncr.lifecycle.closure import ClosureFacts,failed_closure_conditions,build_closure_facts
from ncr.lifecycle.transitions import close_ncr, transition_ncr
from ncr.models import Entity,Status,EffectivenessResult,Severity,Role,CapaStatus
from ncr.containment.containment import add_containment
from ncr.exceptions import InvalidTransitionError, ValidationError

def test_invalid_direct_transition_to_closed_returns_409(sample_ncr,audit_log):
    """Try to move an open NCR straight to closed.
    The workflow must return a conflict and leave the audit log empty.
    """
    with pytest.raises(InvalidTransitionError) as error:
        transition_ncr(
            ncr=sample_ncr,
            target=Status.CLOSED,
            actor="Quality Manager",
            audit_log=audit_log,
        )

    assert error.value.status_code == 409
    assert sample_ncr.status == Status.OPEN
    assert audit_log.entries() == []

@pytest.fixture
def closure_records(sample_ncr, sample_rca, sample_capa):
    """Prepare records that meet the closure requirements for the sample NCR.
    Tests can change one detail to check which rule blocks closure.
    """
    sample_ncr.detected_at -= timedelta(days=100)
    containment = add_containment(
        ncr=sample_ncr,
        action="Isolated the affected lot",
        owner="Quality Engineer",
        done_at=sample_ncr.detected_at + timedelta(hours=1),
    )
    rca = replace(sample_rca, approved_at=sample_ncr.detected_at + timedelta(days=2))
    implemented_at = rca.approved_at + timedelta(days=7)
    verified_capa = replace(
        sample_capa,
        status=CapaStatus.VERIFIED,
        due_date=implemented_at.date(),
        implemented_at=implemented_at,
        effectiveness_check_due=implemented_at.date() + timedelta(days=90),
        effectiveness_result=EffectivenessResult.EFFECTIVE,
        evidence_ref="Inspection report QC-42",
    )
    return dict(
        containment=containment,
        rca=rca,
        capas=[verified_capa],
        closing_note="Follow-up inspection confirmed the correction.",
        actor="Quality Manager",
        actor_role=Role.QUALITY_MANAGER,
    )


def test_closure_is_rejected_with_one_pending_capa(sample_ncr, sample_capa, closure_records, audit_log):
    """Try to close an NCR with one verified CAPA and one pending CAPA.
    Every linked action must be verified effective.
    """
    sample_ncr.status = Status.VERIFYING
    closure_records["capas"].append(replace(sample_capa, capa_id=uuid4()))

    with pytest.raises(ValidationError, match="CAPAs not all verified effective"):
        close_ncr(sample_ncr, audit_log=audit_log, **closure_records)

    assert sample_ncr.status == Status.VERIFYING
    assert audit_log.entries() == []


def test_another_ncr_cannot_use_eligible_records(sample_ncr, closure_records, audit_log):
    """Try to close one NCR using records that qualify for a different NCR.
    The target report must stay under verification.
    """
    other_ncr = replace(sample_ncr, ncr_id=uuid4(), status=Status.VERIFYING)

    with pytest.raises(ValidationError, match="Cannot close NCR"):
        close_ncr(other_ncr, audit_log=audit_log, **closure_records)

    assert other_ncr.status == Status.VERIFYING
    assert audit_log.entries() == []


def test_generic_transition_cannot_close_verifying_ncr(sample_ncr, audit_log):
    """Try to close an NCR with the general transition function.
    Closure requires the dedicated operation and its supporting records.
    """
    sample_ncr.status = Status.VERIFYING

    with pytest.raises(InvalidTransitionError) as error:
        transition_ncr(sample_ncr, Status.CLOSED, "Quality Manager", audit_log)

    assert error.value.status_code == 409
    assert sample_ncr.status == Status.VERIFYING
    assert audit_log.entries() == []


def test_close_requires_verifying_ncr(sample_ncr, closure_records, audit_log):
    """Try to close an open NCR with otherwise eligible records.
    The NCR must reach verification first.
    """
    with pytest.raises(InvalidTransitionError):
        close_ncr(sample_ncr, audit_log=audit_log, **closure_records)

    assert sample_ncr.status == Status.OPEN
    assert audit_log.entries() == []


@pytest.mark.parametrize(("field", "value", "reason"), [
    ("actor_role", Role.QUALITY_ENGINEER, "not the quality manager"),
    ("closing_note", " ", "closing note missing"),
])
def test_close_requires_manager_and_note(sample_ncr, closure_records, audit_log, field, value, reason):
    """Try closure with the wrong role or a blank note.
    Both the Quality Manager role and the note are required.
    """
    sample_ncr.status = Status.VERIFYING
    closure_records[field] = value

    with pytest.raises(ValidationError, match=reason):
        close_ncr(sample_ncr, audit_log=audit_log, **closure_records)

    assert sample_ncr.status == Status.VERIFYING
    assert audit_log.entries() == []


@pytest.mark.parametrize("missing", ["implemented_at", "evidence_ref"])
def test_incomplete_verification_blocks_closure(sample_ncr, closure_records, audit_log, missing):
    """Try closure when a verified action lacks its implementation time or evidence.
    The NCR must stay under verification and gain no audit entry.
    """
    sample_ncr.status = Status.VERIFYING
    capa = closure_records["capas"][0]
    closure_records["capas"] = [replace(capa, **{missing: None})]

    with pytest.raises(ValidationError, match="CAPAs not all verified effective"):
        close_ncr(sample_ncr, audit_log=audit_log, **closure_records)

    assert sample_ncr.status == Status.VERIFYING
    assert audit_log.entries() == []


def test_failed_closure_conditions_returns_all_failures():
    """Set every closure check to false and collect the reasons.
    The function should report all failures in one response.
    """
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
    """Check closure with no supporting records, a blank note, and the wrong role.
    Every condition should be marked unmet.
    """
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

def test_build_closure_facts_with_ineffective_capa(sample_capa,sample_ncr):
    """Check closure with a CAPA whose result was ineffective.
    The requirement for effective CAPAs should fail.
    """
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

def test_build_closure_facts_rejects_capa_not_verified(sample_capa,sample_ncr):
    """Give a CAPA an effective result while its status is still implemented.
    The closure check still requires verified status.
    """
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

def test_build_closure_facts_rejects_capa_belonging_to_another_ncr(sample_capa,sample_ncr):
    """Pass a verified CAPA that belongs to another NCR.
    The action cannot count toward closure of the target NCR.
    """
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

def test_build_closure_facts_rejects_rca_belonging_to_another_ncr(sample_rca,sample_ncr):
    """Pass an approved RCA that belongs to another NCR.
    The target NCR still needs its own approval.
    """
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

def test_build_closure_facts_rejects_rca_without_approver(sample_rca,sample_ncr):
    """Remove the approver name from the RCA before checking closure.
    The RCA should no longer count as approved.
    """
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

def test_build_closure_facts_rejects_containment_from_another_ncr(sample_ncr):
    """Pass completed containment for a different NCR.
    The target report's containment requirement should remain unmet.
    """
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

def test_transition_to_contained_requires_valid_containment(sample_ncr,audit_log):
    """Try to move an open NCR to contained without a containment record.
    Validation should prevent the change and leave the audit log empty.
    """
    with pytest.raises(ValidationError) as error:
        transition_ncr(
            ncr=sample_ncr,
            target=Status.CONTAINED,
            actor="Quality Engineer",
            audit_log=audit_log,
            containment=None,
        )

    assert error.value.status_code == 422
    assert sample_ncr.status == Status.OPEN
    assert audit_log.entries() == []

def test_transition_rejects_empty_actor(sample_ncr, audit_log):
    """Try to change the NCR status with a blank actor name.
    The audit log must stay empty.
        .
    """
    with pytest.raises(
        ValidationError,
        match="Actor cannot be empty",
    ):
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
    """Try to complete a critical NCR's containment without a recorded hold.
    The NCR should stay open.
    """
    sample_ncr.severity = Severity.CRITICAL

    containment = add_containment(
        ncr=sample_ncr,
        action="Isolated affected material",
        owner="Quality Engineer",
        done_at=datetime.now(timezone.utc),
        lot_hold=False,
    )

    containment.lot_hold = False

    with pytest.raises(ValidationError) as error:
        transition_ncr(
            ncr=sample_ncr,
            target=Status.CONTAINED,
            actor="Quality Engineer",
            audit_log=audit_log,
            containment=containment,
        )

    assert error.value.status_code == 422
    assert sample_ncr.status == Status.OPEN
    assert audit_log.entries() == []

def test_critical_ncr_can_transition_after_containment_without_repassing_record(
    sample_ncr,
    audit_log,
):
    """Start investigation on a critical NCR that is already contained.
    This transition can use the NCR's current status without being given the containment record
    again.
    """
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


@pytest.mark.parametrize("missing", ["rca", "capa"])
def test_capa_stage_requires_both_records(sample_ncr, sample_rca, sample_capa, audit_log, missing):
    """Try to enter the CAPA stage with either the RCA or CAPA missing.
    The NCR must remain under investigation.
    """
    sample_ncr.status = Status.INVESTIGATING
    records = {"capa": sample_capa, "rca": sample_rca}
    records[missing] = None
    with pytest.raises(ValidationError):
        transition_ncr(sample_ncr, Status.CAPA_OPEN, "Engineer", audit_log, **records)
    assert sample_ncr.status == Status.INVESTIGATING
    assert audit_log.entries() == []


@pytest.mark.parametrize("foreign", ["rca", "capa"])
def test_capa_stage_rejects_foreign_records(sample_ncr, sample_rca, sample_capa, audit_log, foreign):
    """Try to enter the CAPA stage with an RCA or CAPA linked to another NCR.
    The operation must reject the foreign record before writing an audit entry.
    """
    sample_ncr.status = Status.INVESTIGATING
    records = {"capa": sample_capa, "rca": sample_rca}
    records[foreign] = replace(records[foreign], ncr_id=uuid4())
    with pytest.raises(ValidationError):
        transition_ncr(sample_ncr, Status.CAPA_OPEN, "Engineer", audit_log, **records)
    assert audit_log.entries() == []


def test_pending_capa_cannot_start_verification(sample_ncr, sample_capa, audit_log):
    """Try to move an NCR into verification with a pending action.
    The action must be implemented first.
    """
    sample_ncr.status = Status.CAPA_OPEN
    with pytest.raises(ValidationError, match="implemented CAPA"):
        transition_ncr(sample_ncr, Status.VERIFYING, "Engineer", audit_log, capa=sample_capa)
    assert sample_ncr.status == Status.CAPA_OPEN
    assert audit_log.entries() == []
