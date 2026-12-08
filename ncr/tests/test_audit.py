import pytest
from ncr.audit.log import AuditChange, AuditLog
from ncr.exceptions import PersistenceError, ValidationError
from ncr.models import Entity

def test_audit_log_is_singleton(audit_log):
    """Check that repeated requests for the file-backed audit log return the same object.
    This is the shared log used by core operations.
    """
    first = AuditLog()
    second = AuditLog()

    assert first is second

def test_record_transition_adds_audit_entry(sample_ncr, audit_log):
    """Check the details returned after recording one status change.
    The first entry has ID 1 and a timestamp with a time zone.
    """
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
    """Try to record a change with a blank actor name.
    The log must reject it and keep its history empty.
    """
    with pytest.raises(
        ValidationError,
        match="Actor cannot be empty",
    ):
        audit_log.record_transition(
            entity=Entity.NCR,
            entity_id=sample_ncr.ncr_id,
            from_status="open",
            to_status="contained",
            actor=" ",
        )

    assert audit_log.entries() == []

def test_entries_returns_copies_of_audit_records(
    sample_ncr,
    audit_log,
):
    """Edit an entry returned by the log and read the log again.
    The saved actor name must stay the same.
    """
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

def test_audit_log_loads_existing_entries(audit_log, sample_ncr):
    """Write an entry and reload the file.
    The ID, actor, and old and new statuses must match what was saved.
    """
    audit_log.record_transition(
        entity=Entity.NCR,
        entity_id=sample_ncr.ncr_id,
        from_status="open",
        to_status="contained",
        actor="Quality Engineer",
    )

    audit_log._load_entries()

    entries = audit_log.entries()

    assert len(entries) == 1
    assert entries[0].entity == Entity.NCR
    assert entries[0].entity_id == sample_ncr.ncr_id
    assert entries[0].from_status == "open"
    assert entries[0].to_status == "contained"
    assert entries[0].actor == "Quality Engineer"

def test_audit_log_handles_missing_file(audit_log):
    """Read the log when its file is missing.
    The result should be an empty history.
        .
    """
    audit_log._storage_path.unlink(missing_ok=True)

    audit_log._load_entries()

    assert audit_log.entries() == []

def test_sequential_batches_continue_entry_ids(sample_ncr, audit_log):
    """Save one change followed by a group of changes.
    Every entry should stay in order with consecutive IDs.
    """
    first = audit_log.record_transition(Entity.NCR, sample_ncr.ncr_id, "open", "contained", "Owner")
    changes = [
        AuditChange(Entity.NCR, sample_ncr.ncr_id, "contained", "investigating"),
        AuditChange(Entity.NCR, sample_ncr.ncr_id, "investigating", "capa_open"),
    ]
    batch = audit_log.record_transitions(changes, "Engineer")

    assert audit_log.entries() == [first, *batch]
    assert [entry.id for entry in audit_log.entries()] == [1, 2, 3]


def test_next_save_replaces_unfinished_draft(sample_ncr, audit_log):
    """Leave a partial draft beside a valid audit file and save another change.
    The log should retain both entries and finish without a leftover draft.
    """
    first = audit_log.record_transition(Entity.NCR, sample_ncr.ncr_id, "open", "contained", "Owner")
    draft = audit_log._storage_path.with_suffix(".json.tmp")
    draft.write_text("[{", encoding="utf-8")

    second = audit_log.record_transition(
        Entity.NCR, sample_ncr.ncr_id, "contained", "investigating", "Engineer"
    )
    assert audit_log.entries() == [first, second]
    assert not draft.exists()


def test_invalid_second_entry_does_not_commit_first(sample_ncr, audit_log):
    """Submit two changes with an invalid second entry.
    The entire group must be rejected, including the valid first change.
    """
    first = AuditChange(Entity.NCR, sample_ncr.ncr_id, "open", "contained")
    second = AuditChange(Entity.NCR, sample_ncr.ncr_id, "contained", "")
    with pytest.raises(ValidationError):
        audit_log.record_transitions([first, second], "Engineer")
    assert audit_log.entries() == []


def test_unreadable_history_cannot_be_overwritten(sample_ncr, audit_log):
    """Put invalid JSON in the audit file and try to save an entry.
    The write must fail and preserve the original file contents.
    """
    audit_log._storage_path.write_text("{invalid")
    with pytest.raises(PersistenceError):
        audit_log.record_transition(Entity.NCR, sample_ncr.ncr_id, "open", "contained", "Engineer")
    assert audit_log._storage_path.read_text() == "{invalid"
