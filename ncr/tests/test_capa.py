from datetime import date, timedelta
import pytest
from ncr.capa.capa import create_capa, mark_implemented, escalate_overdue_capa, CapaValidationError
from ncr.models import CapaType, CapaStatus

def test_create_capa_without_rca_returns_422_validation_error():
    with pytest.raises(CapaValidationError) as exc_info:
        create_capa(
            rca=None,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="Quality Engineer",
            due_date=date.today(),
        )

    assert exc_info.value.status_code == 422

def test_create_capa_with_approved_rca(sample_rca):
    due_date = sample_rca.approved_at.date() + timedelta(days=10)

    capa = create_capa(
        rca=sample_rca,
        capa_type=CapaType.CORRECTIVE,
        action="Correct machine alignment",
        owner="Quality Engineer",
        due_date=due_date,
    )

    assert capa.ncr_id == sample_rca.ncr_id
    assert capa.type == CapaType.CORRECTIVE
    assert capa.status == CapaStatus.OPEN
    assert capa.effectiveness_result is None

def test_create_capa_with_unapproved_rca_fails(sample_rca):
    sample_rca.approved_by = ""

    with pytest.raises(ValueError, match="RCA must be approved"):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="Quality Engineer",
            due_date=date.today(),
        )

def test_mark_implemented_updates_capa_and_audit_log(
    sample_capa,
    audit_log,
):
    from datetime import datetime, timezone

    implemented_at = datetime.now(timezone.utc)

    updated = mark_implemented(
        capa=sample_capa,
        implemented_at=implemented_at,
        actor="Quality Engineer",
        audit_log=audit_log,
    )

    assert updated.status == CapaStatus.IMPLEMENTED
    assert updated.implemented_at == implemented_at
    assert sample_capa.status == CapaStatus.OPEN

    entries = audit_log.entries()
    assert len(entries) == 1
    assert entries[0].from_status == "open"
    assert entries[0].to_status == "implemented"

def test_overdue_open_capa_returns_escalation_message(sample_capa):
    sample_capa.due_date = date.today() - timedelta(days=1)

    message = escalate_overdue_capa(sample_capa)

    assert message is not None
    assert "ESCALATION" in message
    assert str(sample_capa.capa_id) in message
    assert sample_capa.owner in message
    assert "Quality Manager" in message

def test_capa_due_today_is_not_escalated(sample_capa):
    sample_capa.due_date = date.today()

    assert escalate_overdue_capa(sample_capa) is None

def test_non_open_capa_is_not_escalated(sample_capa):
    sample_capa.due_date = date.today() - timedelta(days=1)
    sample_capa.status = CapaStatus.IMPLEMENTED

    assert escalate_overdue_capa(sample_capa) is None