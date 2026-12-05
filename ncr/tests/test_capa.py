from datetime import date, timedelta, timezone, datetime
import pytest
from dataclasses import replace
from ncr.capa.capa import create_capa,mark_implemented,escalate_overdue_capa,DomainError,reopen_capa_for_rework
from ncr.models import CapaType, CapaStatus
from ncr.config import CORRECTIVE_DUE_DAYS, PREVENTIVE_DUE_DAYS

def utc_today():
    return datetime.now(timezone.utc).date()

def test_create_capa_without_rca_returns_422_validation_error():
    with pytest.raises(
        DomainError,
        match="CAPA cannot be created without an approved RCA",
    ) as exc_info:
        create_capa(
            rca=None,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="Quality Engineer",
            due_date=utc_today(),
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

    with pytest.raises(
        DomainError,
        match="RCA must be approved before creating a CAPA",
    ):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="Quality Engineer",
            due_date=utc_today(),
        )

def test_mark_implemented_updates_capa_and_audit_log(
    sample_capa,
    audit_log,
):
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
    sample_capa.due_date = utc_today() - timedelta(days=1)

    message = escalate_overdue_capa(sample_capa)

    assert message is not None
    assert "ESCALATION" in message
    assert str(sample_capa.capa_id) in message
    assert sample_capa.owner in message
    assert "Quality Manager" in message

def test_capa_due_today_is_not_escalated(sample_capa):
    sample_capa.due_date = utc_today()

    assert escalate_overdue_capa(sample_capa) is None

def test_non_open_capa_is_not_escalated(sample_capa):
    sample_capa.due_date = utc_today() - timedelta(days=1)
    sample_capa.status = CapaStatus.IMPLEMENTED

    assert escalate_overdue_capa(sample_capa) is None


def test_create_capa_rejects_naive_rca_approval_timestamp(sample_rca):
    sample_rca.approved_at = datetime.now()

    with pytest.raises(
        ValueError,
        match="RCA approval timestamp must be timezone-aware",
    ):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="Quality Engineer",
            due_date=sample_rca.approved_at.date(),
        )

def test_create_capa_rejects_empty_action(sample_rca):
    with pytest.raises(ValueError, match="CAPA action cannot be empty"):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="   ",
            owner="Quality Engineer",
            due_date=sample_rca.approved_at.date(),
        )

def test_create_capa_rejects_empty_owner(sample_rca):
    with pytest.raises(ValueError, match="CAPA owner cannot be empty"):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="   ",
            due_date=sample_rca.approved_at.date(),
        )

def test_create_preventive_capa(sample_rca):
    due_date = (
        sample_rca.approved_at.date()
        + timedelta(days=PREVENTIVE_DUE_DAYS)
    )

    capa = create_capa(
        rca=sample_rca,
        capa_type=CapaType.PREVENTIVE,
        action="Introduce preventive machine inspections",
        owner="Quality Engineer",
        due_date=due_date,
    )

    assert capa.type == CapaType.PREVENTIVE
    assert capa.due_date == due_date
    assert capa.status == CapaStatus.OPEN

def test_create_capa_rejects_due_date_beyond_limit(sample_rca):
    due_date = (
        sample_rca.approved_at.date()
        + timedelta(days=CORRECTIVE_DUE_DAYS + 1)
    )

    with pytest.raises(DomainError, match="CAPA due_date cannot be later"):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="Quality Engineer",
            due_date=due_date,
        )

def test_mark_implemented_rejects_empty_actor(
    sample_capa,
    audit_log,
):
    with pytest.raises(ValueError, match="actor cannot be empty"):
        mark_implemented(
            capa=sample_capa,
            implemented_at=datetime.now(timezone.utc),
            actor="   ",
            audit_log=audit_log,
        )

def test_mark_implemented_rejects_naive_timestamp(
    sample_capa,
    audit_log,
):
    with pytest.raises(
        ValueError,
        match="implemented_at must be timezone-aware",
    ):
        mark_implemented(
            capa=sample_capa,
            implemented_at=datetime.now(),
            actor="Quality Engineer",
            audit_log=audit_log,
        )

def test_reopen_capa_for_rework(sample_capa, audit_log):
    implemented_at = datetime.now(timezone.utc)

    implemented_capa = replace(
        sample_capa,
        status=CapaStatus.IMPLEMENTED,
        implemented_at=implemented_at,
    )

    updated_capa = reopen_capa_for_rework(
        implemented_capa,
        actor="Quality Engineer",
        audit_log=audit_log,
    )

    assert updated_capa.capa_id == implemented_capa.capa_id
    assert updated_capa.status == CapaStatus.IN_PROGRESS
    assert len(audit_log._entries) == 1

def test_mark_implemented_after_rework(sample_capa, audit_log):
    rework_capa = replace(
        sample_capa,
        status=CapaStatus.IN_PROGRESS,
    )

    implemented_at = datetime.now(timezone.utc)

    updated_capa = mark_implemented(
        rework_capa,
        implemented_at,
        actor="Quality Engineer",
        audit_log=audit_log,
    )

    assert updated_capa.status == CapaStatus.IMPLEMENTED
    assert updated_capa.implemented_at == implemented_at
    assert updated_capa.effectiveness_check_due == (
        implemented_at.date() + timedelta(days=90)
    )

def test_create_capa_rejects_invalid_type(sample_rca):
    with pytest.raises(ValueError, match="Invalid CAPA type"):
        create_capa(
            sample_rca,
            "invalid",
            "Correct machine alignment",
            "Quality Engineer",
            utc_today(),
        )

def test_mark_implemented_rejects_invalid_status(sample_capa, audit_log):
    with pytest.raises(
        DomainError,
        match="Only an open or in-progress CAPA",
    ):
        mark_implemented(
            replace(sample_capa, status=CapaStatus.VERIFIED),
            datetime.now(timezone.utc),
            "Quality Engineer",
            audit_log,
        )

def test_reopen_capa_rejects_invalid_status(sample_capa, audit_log):
    with pytest.raises(DomainError, match="Only an implemented CAPA"):
        reopen_capa_for_rework(
            sample_capa,
            "Quality Engineer",
            audit_log,
        )

def test_reopen_capa_rejects_empty_actor(sample_capa, audit_log):
    implemented_capa = replace(
        sample_capa,
        status=CapaStatus.IMPLEMENTED,
    )

    with pytest.raises(ValueError, match="actor cannot be empty"):
        reopen_capa_for_rework(
            implemented_capa,
            "",
            audit_log,
        )