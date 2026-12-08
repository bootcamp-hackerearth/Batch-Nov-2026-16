from datetime import timedelta, datetime, timezone
from dataclasses import replace
import pytest
from ncr.capa.capa import (
    create_capa,
    mark_implemented,
    escalate_overdue_capa,
    reopen_capa_for_rework,
)
from ncr.exceptions import DomainError, ValidationError
from ncr.models import CapaType, CapaStatus, Status
from ncr.config import CORRECTIVE_DUE_DAYS, PREVENTIVE_DUE_DAYS

def utc_today():
    """Get today's calendar date in UTC.
    The CAPA rules use UTC when they check deadlines.
        .
    """
    return datetime.now(timezone.utc).date()

def test_create_capa_without_rca_returns_422_validation_error():
    """Try to create a CAPA without an approved RCA.
    The request should fail with a domain error carrying status code 422.
    """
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
    """Create a corrective action with a valid RCA and due date.
    The new CAPA starts open and belongs to the RCA's NCR.
    """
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

def test_create_capa_rejects_empty_action(sample_rca):
    """Try to create a CAPA with blank action text.
    The record must describe what someone will do.
    """
    with pytest.raises(
        ValidationError,
        match="CAPA action cannot be empty",
    ):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="   ",
            owner="Quality Engineer",
            due_date=sample_rca.approved_at.date(),
        )

def test_create_capa_rejects_empty_owner(sample_rca):
    """Try to create a CAPA with a blank owner.
    Every action must have someone assigned to it.
    """
    with pytest.raises(
        ValidationError,
        match="CAPA owner cannot be empty",
    ):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="   ",
            due_date=sample_rca.approved_at.date(),
        )

def test_create_preventive_capa(sample_rca):
    """Create a preventive CAPA with a valid due date.
    The result must keep the preventive type and start open.
    """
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
    """Set a corrective action due one day beyond the allowed limit.
    The deadline is at most 30 days after RCA approval.
    """
    due_date = (sample_rca.approved_at.date()+ timedelta(days=CORRECTIVE_DUE_DAYS + 1))

    with pytest.raises(
        DomainError,
        match="CAPA due_date cannot be later",
    ):
        create_capa(
            rca=sample_rca,
            capa_type=CapaType.CORRECTIVE,
            action="Correct machine alignment",
            owner="Quality Engineer",
            due_date=due_date,
        )

def test_create_capa_rejects_invalid_type(sample_rca):
    """Pass an action type outside the supported CAPA types.
    The core operation must raise a validation error.
    """
    with pytest.raises(
        ValidationError,
        match="Invalid CAPA type",
    ):
        create_capa(
            sample_rca,
            "invalid",
            "Correct machine alignment",
            "Quality Engineer",
            utc_today(),
        )

def test_mark_implemented_updates_capa_and_audit_log(
    sample_capa,
    sample_rca,
    audit_log,
):
    """Implement an open CAPA and check the audit entry.
    The function returns a new implemented record while the original object stays open.
    """
    implemented_at = datetime.now(timezone.utc)

    updated = mark_implemented(
        capa=sample_capa,
        implemented_at=implemented_at,
        actor="Quality Engineer",
        audit_log=audit_log,
        rca=sample_rca,
    )

    assert updated.status == CapaStatus.IMPLEMENTED
    assert updated.implemented_at == implemented_at
    assert sample_capa.status == CapaStatus.OPEN

    entries = audit_log.entries()

    assert len(entries) == 1
    assert entries[0].from_status == "open"
    assert entries[0].to_status == "implemented"

def test_mark_implemented_rejects_empty_actor(
    sample_capa,
    sample_rca,
    audit_log,
):
    """Try to implement a CAPA with a blank actor name.
    Every implementation needs a person named in the audit history.
    """
    with pytest.raises(
        ValidationError,
        match="Actor cannot be empty",
    ):
        mark_implemented(
            capa=sample_capa,
            implemented_at=datetime.now(timezone.utc),
            actor="   ",
            audit_log=audit_log,
            rca=sample_rca,
        )

def test_mark_implemented_rejects_naive_timestamp(
    sample_capa,
    sample_rca,
    audit_log,
):
    """Try to record implementation with no time zone on the timestamp.
    The operation must reject the date and time.
    """
    with pytest.raises(ValidationError):
        mark_implemented(
            capa=sample_capa,
            implemented_at=datetime.now(),
            actor="Quality Engineer",
            audit_log=audit_log,
            rca=sample_rca,
        )

def test_mark_implemented_rejects_invalid_status(
    sample_capa,
    sample_rca,
    audit_log,
):
    """Try to implement a CAPA that has already been verified.
    Only open or in-progress actions can be implemented.
    """
    invalid_capa = replace(
        sample_capa,
        status=CapaStatus.VERIFIED,
    )

    with pytest.raises(
        DomainError,
        match="Only an open or in-progress CAPA",
    ):
        mark_implemented(
            invalid_capa,
            datetime.now(timezone.utc),
            "Quality Engineer",
            audit_log,
            rca=sample_rca,
        )

def test_overdue_open_capa_returns_escalation_message(sample_capa):
    """Set an open action's due date to yesterday and check for escalation.
    The message should identify the action as overdue.
    """
    sample_capa.due_date = utc_today() - timedelta(days=1)

    message = escalate_overdue_capa(sample_capa)

    assert message is not None
    assert "ESCALATION" in message
    assert str(sample_capa.capa_id) in message
    assert sample_capa.owner in message
    assert "Quality Manager" in message

def test_capa_due_today_is_not_escalated(sample_capa):
    """Set an open action's due date to today.
    It should become overdue only after that date passes.
    """
    sample_capa.due_date = utc_today()

    assert escalate_overdue_capa(sample_capa) is None

def test_non_open_capa_is_not_escalated(sample_capa):
    """Check escalation on a CAPA outside the open status.
    The overdue escalation applies only to open actions.
    """
    sample_capa.due_date = utc_today() - timedelta(days=1)
    sample_capa.status = CapaStatus.IMPLEMENTED

    assert escalate_overdue_capa(sample_capa) is None

def test_reopen_capa_for_rework(sample_capa, audit_log):
    """Move an implemented CAPA back to in progress.
    Rework keeps the same CAPA ID and records a status change.
    """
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
    assert len(audit_log.entries()) == 1

def test_mark_implemented_after_rework(sample_capa, sample_rca, audit_log):
    """Implement a CAPA that is back in progress.
    Its effectiveness check date should be 90 days after the new implementation.
    """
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
        rca=sample_rca,
    )

    assert updated_capa.status == CapaStatus.IMPLEMENTED
    assert updated_capa.implemented_at == implemented_at
    assert updated_capa.effectiveness_check_due == (
        implemented_at.date() + timedelta(days=90)
    )

def test_reopen_capa_rejects_invalid_status(sample_capa, audit_log):
    """Try to reopen an action that is still open.
    The rework operation only accepts an implemented CAPA.
    """
    with pytest.raises(
        DomainError,
        match="Only an implemented CAPA",
    ):
        reopen_capa_for_rework(
            sample_capa,
            "Quality Engineer",
            audit_log,
        )

def test_reopen_capa_rejects_empty_actor(sample_capa, audit_log):
    """Try to reopen an implemented CAPA with a blank actor name.
    The audit entry needs a person who made the change.
    """
    implemented_capa = replace(
        sample_capa,
        status=CapaStatus.IMPLEMENTED,
    )

    with pytest.raises(
        ValidationError,
        match="Actor cannot be empty",
    ):
        reopen_capa_for_rework(
            implemented_capa,
            "",
            audit_log,
        )

@pytest.mark.parametrize("invalid", [None, "yesterday"])
def test_implementation_timestamp_type_checked_before_use(sample_capa, audit_log, invalid):
    """Supply a missing timestamp and then plain text as the timestamp.
    Both should raise a validation error and leave the audit log empty.
    """
    with pytest.raises(ValidationError, match="datetime"):
        mark_implemented(sample_capa, invalid, "Owner", audit_log, rca=None)
    assert audit_log.entries() == []


def test_capa_rejects_short_legacy_five_why(sample_rca):
    """Try to create a CAPA from an older 5-Why record with only one cause.
    The approved RCA still has to meet the current minimum of three.
    """
    short_rca = replace(sample_rca, cause_chain=["one cause"])
    with pytest.raises(ValidationError, match="3 cause levels"):
        create_capa(short_rca, CapaType.CORRECTIVE, "Adjust", "Owner", utc_today())


@pytest.mark.parametrize(("offset", "reason"), [
    (timedelta(days=1), "in the future"),
    (-timedelta(seconds=1), "predate RCA approval"),
])
def test_implementation_timestamp_must_follow_rca(sample_ncr, sample_rca, sample_capa,
                                                  audit_log, offset, reason):
    """Try an implementation time before RCA approval and one in the future.
    Both should be rejected before any audit entry is written.
    """
    sample_ncr.status = Status.CAPA_OPEN
    with pytest.raises(ValidationError, match=reason):
        mark_implemented(sample_capa, sample_rca.approved_at + offset, "Owner", audit_log,
                         ncr=sample_ncr, rca=sample_rca)
    assert audit_log.entries() == []
