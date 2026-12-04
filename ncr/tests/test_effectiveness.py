from datetime import date, timedelta
from ncr.capa.effectiveness import create_effectiveness_reminder, record_effectiveness, verify_capa
from ncr.models import CapaStatus, EffectivenessResult, Status

def test_effectiveness_reminder_is_created_when_due(sample_capa):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = date.today()

    reminder = create_effectiveness_reminder(sample_capa)

    assert reminder is not None
    assert "Reminder" in reminder
    assert str(sample_capa.capa_id) in reminder

def test_no_reminder_before_effectiveness_due_date(sample_capa):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = date.today() + timedelta(days=10)

    assert create_effectiveness_reminder(sample_capa) is None

def test_no_reminder_after_effectiveness_result_is_recorded(sample_capa):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = date.today()
    sample_capa.effectiveness_result = EffectivenessResult.EFFECTIVE

    assert create_effectiveness_reminder(sample_capa) is None

def test_no_reminder_before_capa_is_implemented(sample_capa):
    sample_capa.status = CapaStatus.OPEN
    sample_capa.effectiveness_check_due = date.today()

    assert create_effectiveness_reminder(sample_capa) is None

def test_effective_result_verifies_capa(sample_capa, audit_log):
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = date.today() - timedelta(days=1)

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
    assert len(audit_log.entries()) == 1

def test_not_effective_result_requests_ncr_reopening(
    sample_ncr,
    sample_capa,
    audit_log,
):
    sample_ncr.status = Status.VERIFYING
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.effectiveness_check_due = date.today() - timedelta(days=1)

    updated = verify_capa(
        ncr=sample_ncr,
        capa=sample_capa,
        result=EffectivenessResult.NOT_EFFECTIVE,
        evidence_ref="TEST-REPORT-002",
        actor="Quality Manager",
        audit_log=audit_log,
    )

    assert updated.effectiveness_result == EffectivenessResult.NOT_EFFECTIVE
    assert updated.status == CapaStatus.IMPLEMENTED
    assert sample_ncr.status == Status.INVESTIGATING
    assert len(audit_log.entries()) == 1
    assert audit_log.entries()[0].entity.value == "ncr"