from datetime import timedelta, datetime, timezone
from uuid import uuid4
from pathlib import Path
import pytest
from ncr.capa.effectiveness import (
    create_effectiveness_reminder,
    record_effectiveness,
    verify_capa,
)
from ncr.exceptions import DomainError, PersistenceError, ValidationError
from ncr.models import (
    CapaStatus,
    EffectivenessResult,
    Entity,
    Status,
)

def utc_today():
    """Get today's calendar date in UTC.
    This keeps the test dates aligned with the verification dates used by the application.
    """
    return datetime.now(timezone.utc).date()

def test_effectiveness_reminder_is_created_when_due(sample_capa):
    """Make an implemented CAPA due for verification today.
    The reminder should include the action's ID.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today()

    reminder = create_effectiveness_reminder(sample_capa)

    assert reminder is not None
    assert "Reminder" in reminder
    assert str(sample_capa.capa_id) in reminder

def test_no_reminder_before_effectiveness_due_date(sample_capa):
    """Set the effectiveness check date in the future.
    The implemented CAPA should get no reminder yet.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() + timedelta(days=10)
    )

    assert create_effectiveness_reminder(sample_capa) is None

def test_no_reminder_after_effectiveness_result_is_recorded(sample_capa):
    """Give a due CAPA a recorded effectiveness result.
    A check with a saved result needs no reminder.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today()
    sample_capa.effectiveness_result = EffectivenessResult.EFFECTIVE

    assert create_effectiveness_reminder(sample_capa) is None

def test_no_reminder_before_capa_is_implemented(sample_capa):
    """Set a check date on an open CAPA.
    The reminder is only for implemented actions.
        .
    """
    sample_capa.status = CapaStatus.OPEN
    sample_capa.effectiveness_check_due = utc_today()

    assert create_effectiveness_reminder(sample_capa) is None

def test_effective_result_verifies_capa(sample_capa, audit_log):
    """Record an effective result with evidence and inspect the updated action.
    It should move to verified and add a CAPA audit entry.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() - timedelta(days=1)
    )

    updated, reopen = record_effectiveness(
        capa=sample_capa,
        result=EffectivenessResult.EFFECTIVE,
        evidence_ref="TEST-REPORT-001",
        actor="Quality Manager",
        audit_log=audit_log,
    )

    assert updated.status == CapaStatus.VERIFIED
    assert updated.effectiveness_result == EffectivenessResult.EFFECTIVE
    assert updated.evidence_ref == "TEST-REPORT-001"
    assert reopen is False

    entries = audit_log.entries()

    assert len(entries) == 1
    assert entries[0].entity == Entity.CAPA
    assert entries[0].from_status == CapaStatus.IMPLEMENTED.value
    assert entries[0].to_status == CapaStatus.VERIFIED.value

def test_not_effective_result_requests_ncr_reopening(
    sample_ncr,
    sample_capa,
    audit_log,
):
    """Record an ineffective result on a CAPA under verification.
    The CAPA goes back to in progress and its NCR goes back to investigation, with both changes
    logged.
    """
    sample_ncr.status = Status.VERIFYING
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() - timedelta(days=1)
    )

    updated = verify_capa(
        ncr=sample_ncr,
        capa=sample_capa,
        result=EffectivenessResult.NOT_EFFECTIVE,
        evidence_ref="TEST-REPORT-002",
        actor="Quality Manager",
        audit_log=audit_log,
    )

    assert updated.effectiveness_result == (
        EffectivenessResult.NOT_EFFECTIVE
    )
    assert updated.evidence_ref == "TEST-REPORT-002"
    assert updated.status == CapaStatus.IN_PROGRESS
    assert sample_ncr.status == Status.INVESTIGATING

    entries = audit_log.entries()

    assert len(entries) == 2

    assert entries[0].entity == Entity.CAPA
    assert entries[0].from_status == CapaStatus.IMPLEMENTED.value
    assert entries[0].to_status == CapaStatus.IN_PROGRESS.value

    assert entries[1].entity == Entity.NCR
    assert entries[1].from_status == Status.VERIFYING.value
    assert entries[1].to_status == Status.INVESTIGATING.value

def test_effectiveness_result_cannot_be_overwritten(
    sample_capa,
    audit_log,
):
    """Record a result and try to submit another result on the updated CAPA.
    Each implementation may have only one result.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() - timedelta(days=1)
    )

    updated, reopen = record_effectiveness(
        capa=sample_capa,
        result=EffectivenessResult.EFFECTIVE,
        evidence_ref="TEST-REPORT-003",
        actor="Quality Manager",
        audit_log=audit_log,
    )

    assert updated.effectiveness_result == (
        EffectivenessResult.EFFECTIVE
    )
    assert reopen is False

    with pytest.raises(
        DomainError,
        match="Effectiveness result has already been recorded",
    ):
        record_effectiveness(
            capa=updated,
            result=EffectivenessResult.EFFECTIVE,
            evidence_ref="TEST-REPORT-004",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_check_requires_implemented_capa(
    sample_capa,
    audit_log,
):
    """Try to verify an action that is still open.
    Verification requires the action to have been implemented.
    """
    sample_capa.status = CapaStatus.OPEN

    with pytest.raises(
        DomainError,
        match="CAPA must be implemented",
    ):
        record_effectiveness(
            capa=sample_capa,
            result=EffectivenessResult.EFFECTIVE,
            evidence_ref="TEST-REPORT-005",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_check_rejects_early_check(
    sample_capa,
    audit_log,
):
    """Try to record a result before the check is due.
    The operation must reject early verification.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() + timedelta(days=5)
    )

    with pytest.raises(
        DomainError,
        match="not due yet",
    ):
        record_effectiveness(
            capa=sample_capa,
            result=EffectivenessResult.EFFECTIVE,
            evidence_ref="TEST-REPORT-006",
            actor="Quality Manager",
            audit_log=audit_log,
        )

@pytest.mark.parametrize("result", list(EffectivenessResult))
@pytest.mark.parametrize("evidence_ref", [None, "", " "])
def test_effectiveness_check_requires_evidence(
    sample_ncr,
    sample_capa,
    audit_log,
    result,
    evidence_ref,
):
    """Try both results with missing, empty, or blank evidence.
    Each attempt should leave the CAPA and NCR statuses and the audit log unchanged.
    """
    sample_ncr.status = Status.VERIFYING
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() - timedelta(days=1)
    )

    with pytest.raises(
        ValidationError,
        match="Evidence reference cannot be empty",
    ):
        verify_capa(
            ncr=sample_ncr,
            capa=sample_capa,
            result=result,
            evidence_ref=evidence_ref,
            actor="Quality Manager",
            audit_log=audit_log,
        )

    assert sample_ncr.status == Status.VERIFYING
    assert sample_capa.status == CapaStatus.IMPLEMENTED
    assert sample_capa.effectiveness_result is None
    assert audit_log.entries() == []

@pytest.mark.parametrize("result", list(EffectivenessResult))
def test_verify_capa_rejects_unrelated_ncr(sample_ncr, sample_capa, audit_log, result):
    """Try both results with a CAPA from another NCR.
    The check must fail before it changes either record or writes an audit entry.
    """
    sample_ncr.status = Status.VERIFYING
    sample_capa.ncr_id = uuid4()
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today()

    with pytest.raises(ValidationError, match="CAPA does not belong to this NCR"):
        verify_capa(
            ncr=sample_ncr,
            capa=sample_capa,
            result=result,
            evidence_ref="TEST-REPORT",
            actor="Quality Manager",
            audit_log=audit_log,
        )

    assert sample_ncr.status == Status.VERIFYING
    assert sample_capa.status == CapaStatus.IMPLEMENTED
    assert sample_capa.effectiveness_result is None
    assert audit_log.entries() == []

def test_effectiveness_check_requires_actor(
    sample_capa,
    audit_log,
):
    """Try to record a result with a blank actor name.
    The audit entry must identify who recorded the check.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() - timedelta(days=1)
    )

    with pytest.raises(
        ValidationError,
        match="Actor cannot be empty",
    ):
        record_effectiveness(
            capa=sample_capa,
            result=EffectivenessResult.EFFECTIVE,
            evidence_ref="TEST-REPORT-007",
            actor=" ",
            audit_log=audit_log,
        )

def test_verify_capa_rejects_reopening_when_transition_is_invalid(
    sample_ncr,
    sample_capa,
    audit_log,
):
    """Try to record an ineffective result while the NCR is still open.
    Only an NCR at the CAPA or verification stage can be reopened this way.
    """
    sample_ncr.status = Status.OPEN
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() - timedelta(days=1)
    )

    with pytest.raises(
        DomainError,
        match="NCR cannot be verified or reopened from its current status",
    ):
        verify_capa(
            ncr=sample_ncr,
            capa=sample_capa,
            result=EffectivenessResult.NOT_EFFECTIVE,
            evidence_ref="TEST-REPORT-008",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_check_rejects_invalid_result(
    sample_capa,
    audit_log,
):
    """Pass a value outside the allowed effectiveness results.
    The operation must raise a validation error.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = (
        utc_today() - timedelta(days=1)
    )

    with pytest.raises(
        ValidationError,
        match="Invalid effectiveness result",
    ):
        record_effectiveness(
            capa=sample_capa,
            result="invalid",
            evidence_ref="TEST-REPORT-009",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_reminder_contains_due_date(sample_capa):
    """Generate a reminder for a check that is due.
    The message should include the actual check date.
    """
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today()

    reminder = create_effectiveness_reminder(sample_capa)

    assert reminder == (
        f"Reminder: Effectiveness check for CAPA {sample_capa.capa_id} "
        f"is due on {sample_capa.effectiveness_check_due}."
    )

@pytest.mark.parametrize("start", [Status.CAPA_OPEN, Status.VERIFYING])
def test_failed_audit_replace_can_be_retried(sample_ncr, sample_capa, audit_log, monkeypatch, start):
    """Fail the audit write during an ineffective check, then retry.
    The first attempt must leave the prior file and both records intact, and the retry must
    record each change once.
    """
    sample_ncr.status = start
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=90)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today()
    previous = audit_log.record_transition(
        Entity.CAPA, sample_capa.capa_id, "open", "implemented", "Owner"
    )
    original_file = audit_log._storage_path.read_bytes()

    def fail_replace(*args):
        """Simulate a file replacement error during the audit write.
        The test uses it to check what survives a failed save.
        """
        raise OSError("simulated write failure")

    args = (sample_ncr, sample_capa, EffectivenessResult.NOT_EFFECTIVE, "QC-1", "Owner", audit_log)
    with monkeypatch.context() as patch:
        patch.setattr(Path, "replace", fail_replace)
        with pytest.raises(PersistenceError):
            verify_capa(*args)

    assert sample_ncr.status == start
    assert sample_capa.status == CapaStatus.IMPLEMENTED
    assert sample_capa.effectiveness_result is None
    assert audit_log._entries == [previous]
    assert audit_log._storage_path.read_bytes() == original_file

    updated = verify_capa(*args)
    assert updated.status == CapaStatus.IN_PROGRESS
    assert sample_ncr.status == Status.INVESTIGATING
    statuses = [entry.to_status for entry in audit_log.entries()]
    expected = ["implemented"]
    if start == Status.CAPA_OPEN:
        expected.append("verifying")
    assert statuses == expected + ["in_progress", "investigating"]


def test_stale_capa_cannot_record_a_second_result(sample_ncr, sample_capa, audit_log):
    """Keep an older copy of an implemented CAPA and submit it after a successful check.
    The audit history should preserve the first result and its evidence.
    """
    from ncr.exceptions import ConflictError

    sample_ncr.status = Status.VERIFYING
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=91)
    sample_capa.effectiveness_check_due = utc_today()
    sample_capa.status = CapaStatus.IMPLEMENTED
    verify_capa(sample_ncr, sample_capa, EffectivenessResult.EFFECTIVE, "QC-1", "Owner", audit_log)

    with pytest.raises(ConflictError, match="CAPA has changed"):
        verify_capa(sample_ncr, sample_capa, EffectivenessResult.NOT_EFFECTIVE, "QC-2", "Owner", audit_log)

    assert sample_ncr.status == Status.VERIFYING
    entries = audit_log.entries()
    assert len(entries) == 1
    assert entries[0].effectiveness_result == EffectivenessResult.EFFECTIVE.value
    assert entries[0].evidence_ref == "QC-1"


def test_check_rejects_due_date_before_observation_window(sample_capa, audit_log):
    """Give a recently implemented CAPA a check date of today.
    The operation must still wait 90 days after implementation.
    """
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.implemented_at = datetime.now(timezone.utc) - timedelta(days=1)
    sample_capa.effectiveness_check_due = utc_today()

    with pytest.raises(DomainError, match="not due yet"):
        record_effectiveness(sample_capa, EffectivenessResult.EFFECTIVE, "QC-1", "Owner", audit_log)
    assert audit_log.entries() == []
