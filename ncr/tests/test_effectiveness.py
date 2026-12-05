from datetime import timedelta, datetime, timezone
import pytest
from ncr.capa.effectiveness import create_effectiveness_reminder,record_effectiveness,verify_capa
from ncr.exceptions import DomainError
from ncr.models import CapaStatus, EffectivenessResult, Entity, Status

def utc_today():
    return datetime.now(timezone.utc).date()

def test_effectiveness_reminder_is_created_when_due(sample_capa):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today()

    reminder = create_effectiveness_reminder(sample_capa)

    assert reminder is not None
    assert "Reminder" in reminder
    assert str(sample_capa.capa_id) in reminder

def test_no_reminder_before_effectiveness_due_date(sample_capa):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() + timedelta(days=10)

    assert create_effectiveness_reminder(sample_capa) is None

def test_no_reminder_after_effectiveness_result_is_recorded(sample_capa):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today()
    sample_capa.effectiveness_result = EffectivenessResult.EFFECTIVE

    assert create_effectiveness_reminder(sample_capa) is None

def test_no_reminder_before_capa_is_implemented(sample_capa):
    sample_capa.status = CapaStatus.OPEN
    sample_capa.effectiveness_check_due = utc_today()

    assert create_effectiveness_reminder(sample_capa) is None

def test_effective_result_verifies_capa(sample_capa, audit_log):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() - timedelta(days=1)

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
    sample_ncr.status = Status.VERIFYING
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() - timedelta(days=1)

    updated = verify_capa(
        ncr=sample_ncr,
        capa=sample_capa,
        result=EffectivenessResult.NOT_EFFECTIVE,
        evidence_ref="TEST-REPORT-002",
        actor="Quality Manager",
        audit_log=audit_log,
    )

    assert updated.effectiveness_result == EffectivenessResult.NOT_EFFECTIVE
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

def test_effectiveness_result_cannot_be_overwritten(sample_capa, audit_log):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() - timedelta(days=1)

    updated, reopen = record_effectiveness(
        capa=sample_capa,
        result=EffectivenessResult.NOT_EFFECTIVE,
        evidence_ref="TEST-REPORT-003",
        actor="Quality Manager",
        audit_log=audit_log,
    )

    assert updated.effectiveness_result == EffectivenessResult.NOT_EFFECTIVE
    assert reopen is True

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

def test_effectiveness_check_requires_implemented_capa(sample_capa, audit_log):
    sample_capa.status = CapaStatus.OPEN

    with pytest.raises(ValueError, match="CAPA must be implemented"):
        record_effectiveness(
            capa=sample_capa,
            result=EffectivenessResult.EFFECTIVE,
            evidence_ref="TEST-REPORT-005",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_check_rejects_early_check(sample_capa, audit_log):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() + timedelta(days=5)

    with pytest.raises(ValueError, match="not due yet"):
        record_effectiveness(
            capa=sample_capa,
            result=EffectivenessResult.EFFECTIVE,
            evidence_ref="TEST-REPORT-006",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_check_requires_evidence(sample_capa, audit_log):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() - timedelta(days=1)

    with pytest.raises(ValueError, match="Evidence"):
        record_effectiveness(
            capa=sample_capa,
            result=EffectivenessResult.EFFECTIVE,
            evidence_ref=" ",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_check_requires_actor(sample_capa, audit_log):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() - timedelta(days=1)

    with pytest.raises(ValueError, match="actor cannot be empty"):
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
    sample_ncr.status = Status.OPEN
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() - timedelta(days=1)

    with pytest.raises(ValueError, match="NCR cannot be reopened"):
        verify_capa(
            ncr=sample_ncr,
            capa=sample_capa,
            result=EffectivenessResult.NOT_EFFECTIVE,
            evidence_ref="TEST-REPORT-008",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_check_rejects_invalid_result(sample_capa, audit_log):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() - timedelta(days=1)

    with pytest.raises(ValueError, match="Invalid effectiveness result"):
        record_effectiveness(
            capa=sample_capa,
            result="invalid",
            evidence_ref="TEST-REPORT-009",
            actor="Quality Manager",
            audit_log=audit_log,
        )

def test_effectiveness_reminder_contains_due_date(sample_capa):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today()

    reminder = create_effectiveness_reminder(sample_capa)

    assert reminder == (
        f"Reminder: Effectiveness check for CAPA {sample_capa.capa_id} "
        f"is due on {sample_capa.effectiveness_check_due}."
    )

def test_verify_capa_handles_rejected_ncr_transition(
    sample_ncr,
    sample_capa,
    audit_log,
    monkeypatch,
):
    sample_ncr.status = Status.VERIFYING
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = utc_today() - timedelta(days=1)

    monkeypatch.setattr(
        "ncr.capa.effectiveness.transition_ncr",
        lambda *args, **kwargs: 422,
    )

    with pytest.raises(
        ValueError,
        match="NCR cannot be reopened \\(rejected with code 422\\)",
    ):
        verify_capa(
            ncr=sample_ncr,
            capa=sample_capa,
            result=EffectivenessResult.NOT_EFFECTIVE,
            evidence_ref="TEST-REPORT-009",
            actor="Quality Manager",
            audit_log=audit_log,
        )