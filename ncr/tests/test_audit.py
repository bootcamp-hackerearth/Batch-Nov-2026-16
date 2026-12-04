import pytest
from ncr.audit.log import AuditLog
from ncr.models import Entity

def test_audit_log_is_singleton():
    first = AuditLog()
    second = AuditLog()

    assert first is second

def test_record_transition_adds_audit_entry(sample_ncr, audit_log):
    entry = audit_log.record_transition(
        entity=Entity.NCR,
        entity_id=sample_ncr.ncr_id,
        from_status="open",
        to_status="contained",
        actor="Quality Engineer",
    )

    assert entry.id == 1
    assert entry.entity == Entity.NCR
    assert entry.entity_id == sample_ncr.ncr_id
    assert entry.from_status == "open"
    assert entry.to_status == "contained"
    assert entry.actor == "Quality Engineer"
    assert entry.at.tzinfo is not None

def test_audit_log_rejects_empty_actor(sample_ncr, audit_log):
    with pytest.raises(ValueError, match="actor cannot be empty"):
        audit_log.record_transition(
            entity=Entity.NCR,
            entity_id=sample_ncr.ncr_id,
            from_status="open",
            to_status="contained",
            actor=" ",
        )

    assert audit_log.entries() == []

def test_entries_returns_copies_of_audit_records(sample_ncr, audit_log):
    audit_log.record_transition(
        entity=Entity.NCR,
        entity_id=sample_ncr.ncr_id,
        from_status="open",
        to_status="contained",
        actor="Quality Engineer",
    )

    returned_entries = audit_log.entries()
    returned_entries[0].actor = "Modified Actor"

    stored_entries = audit_log.entries()

    assert stored_entries[0].actor == "Quality Engineer"