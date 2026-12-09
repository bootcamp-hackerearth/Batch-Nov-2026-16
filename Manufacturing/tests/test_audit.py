
import pytest
from dataclasses import FrozenInstanceError

from ncr.audit import record_transition, get_entity_history
from ncr.intake.ncr import create_ncr
from ncr.lifecycle import transition_ncr


def test_record_transition():
    logs = []

    log = record_transition(
        logs,
        "NCR",
        "NCR-001",
        "open",
        "contained",
        "Inspector-01",
    )

    assert len(logs) == 1
    assert log.entity == "NCR"
    assert log.entity_id == "NCR-001"
    assert log.from_status == "open"
    assert log.to_status == "contained"
    assert log.actor == "Inspector-01"


def test_record_transition_requires_actor():
    logs = []

    with pytest.raises(ValueError, match="Actor is required"):
        record_transition(
            logs,
            "NCR",
            "NCR-001",
            "open",
            "contained",
            "",
        )

    assert logs == []


def test_audit_log_is_immutable():
    logs = []

    log = record_transition(
        logs,
        "NCR",
        "NCR-001",
        "open",
        "contained",
        "Inspector-01",
    )

    with pytest.raises(FrozenInstanceError):
        log.actor = "Another User"


def test_get_entity_history():
    logs = []

    record_transition(
        logs, "NCR", "NCR-001",
        "open", "contained", "Inspector-01"
    )
    record_transition(
        logs, "NCR", "NCR-002",
        "open", "contained", "Inspector-02"
    )
    record_transition(
        logs, "NCR", "NCR-001",
        "contained", "investigating", "Engineer-01"
    )

    history = get_entity_history(logs, "NCR-001")

    assert len(history) == 2
    assert all(log.entity_id == "NCR-001" for log in history)


def test_get_entity_history_returns_empty_list():
    logs = []

    history = get_entity_history(logs, "NCR-999")

    assert history == []


def test_lifecycle_transition_creates_audit_log():
    ncr = create_ncr(
        source="incoming",
        item_id="PUMP-601",
        quantity=2,
        severity="major",
        description="Audit integration test",
        detected_by="Inspector-01",
        lot_id="LOT-601",
    )

    logs = []

    transition_ncr(
        ncr,
        "contained",
        audit_logs=logs,
        actor="Inspector-01",
    )

    assert ncr.status == "contained"
    assert len(logs) == 1
    assert logs[0].from_status == "open"
    assert logs[0].to_status == "contained"
    assert logs[0].actor == "Inspector-01"
