import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple
from uuid import UUID
from ncr.models import CAPA, Entity, TransitionLog
from ncr.exceptions import ConflictError, PersistenceError, ValidationError

class AuditChange(NamedTuple):
    entity: Entity
    entity_id: UUID
    from_status: str
    to_status: str
    closing_note: str | None = None
    effectiveness_result: str | None = None
    evidence_ref: str | None = None
    implemented_at: datetime | None = None


@dataclass
class AuditEntry(TransitionLog):
    closing_note: str | None = None
    effectiveness_result: str | None = None
    evidence_ref: str | None = None
    implemented_at: datetime | None = None

class AuditLog:
    """
    Single-writer JSON audit trail (F-08).
    """

    _instance = None
    _storage_path = Path(__file__).with_name("transition_log.json")

    def __new__(cls):
        """Create the shared file-backed audit log when it is first requested.
        Later calls reuse that same object.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self) -> None:
        """Load audit history when the shared log is first initialized.
        Later calls keep the existing in-memory list until an operation reloads it.
        """
        if not hasattr(self, "_entries"):
            self._load_entries()

    def _load_entries(self) -> None:
        """Refresh the in-memory entries from the audit file.
        A missing file means empty history, and an unreadable or invalid file raises a
        persistence error.
        """

        if not self._storage_path.exists():
            self._entries = []
            return

        try:
            self._entries = self._read_entries()
        except (OSError, ValueError, KeyError, TypeError, ValidationError) as exc:
            raise PersistenceError("Could not read the audit history.") from exc

    def _read_entries(self) -> list[AuditEntry]:
        """Read the audit file and turn its JSON list into audit entries.
        A blank file returns an empty list.
        """
        with self._storage_path.open("r", encoding="utf-8") as file:
            content = file.read().strip()

        if not content:
            return []

        data = json.loads(content)
        if not isinstance(data, list):
            raise ValueError("Audit history must be a JSON array.")

        return self.deserialize_entries(data)

    @staticmethod
    def deserialize_entries(data: list[dict]) -> list[AuditEntry]:
        """Rebuild audit entries from dictionaries, converting IDs and dates back to their
        Python types.
        Older entries can omit notes, evidence, and implementation details.
        """
        return [
            AuditEntry(
                id=entry["id"],
                entity=Entity(entry["entity"]),
                entity_id=UUID(entry["entity_id"]),
                from_status=entry["from_status"],
                to_status=entry["to_status"],
                actor=entry["actor"],
                at=datetime.fromisoformat(entry["at"]),
                closing_note=entry.get("closing_note"),
                effectiveness_result=entry.get("effectiveness_result"),
                evidence_ref=entry.get("evidence_ref"),
                implemented_at=(
                    datetime.fromisoformat(entry["implemented_at"])
                    if entry.get("implemented_at") is not None else None
                ),
            )
            for entry in data
        ]

    @staticmethod
    def serialize_entries(entries: list[AuditEntry]) -> list[dict]:
        """Convert audit entries into dictionaries that JSON can save.
        IDs and timestamps become strings, and notes and evidence stay with their entries.
        """
        return [
            {
                "id": entry.id,
                "entity": entry.entity.value,
                "entity_id": str(entry.entity_id),
                "from_status": entry.from_status,
                "to_status": entry.to_status,
                "actor": entry.actor,
                "at": entry.at.isoformat(),
                "closing_note": entry.closing_note,
                "effectiveness_result": entry.effectiveness_result,
                "evidence_ref": entry.evidence_ref,
                "implemented_at": entry.implemented_at.isoformat() if entry.implemented_at else None,
            }
            for entry in entries
        ]

    def _write_entries(self, entries: list[AuditEntry]) -> None:
        """Write the full audit history to a draft file before replacing the previous file.
        A failed write raises a persistence error.
        """
        draft = self._storage_path.with_suffix(".json.tmp")
        try:
            with draft.open("w", encoding="utf-8") as file:
                json.dump(self.serialize_entries(entries), file, indent=4)
            draft.replace(self._storage_path)
        except OSError as exc:
            raise PersistenceError("Could not save the audit history.") from exc

    def record_transition(
        self,
        entity: Entity,
        entity_id: UUID,
        from_status: str,
        to_status: str,
        actor: str,
    ) -> AuditEntry:
        """Save one status change with the actor who made it.
        Return the saved entry, including the ID and time assigned by the audit log.
        """

        change = AuditChange(entity, entity_id, from_status, to_status)
        return self.record_transitions([change], actor)[0]

    def record_transitions(self, changes: list[AuditChange], actor: str) -> list[AuditEntry]:
        """Assign consecutive IDs and a shared timestamp to a group of changes.
        Save the group together before replacing the in-memory history.
        """
        self._load_entries()
        next_id = self._entries[-1].id + 1 if self._entries else 1
        timestamp = datetime.now(timezone.utc)
        new_entries = []
        for change in changes:
            entry = AuditEntry(
                id=next_id,
                entity=change.entity,
                entity_id=change.entity_id,
                from_status=change.from_status,
                to_status=change.to_status,
                actor=actor,
                at=timestamp,
                closing_note=change.closing_note,
                effectiveness_result=change.effectiveness_result,
                evidence_ref=change.evidence_ref,
                implemented_at=change.implemented_at,
            )
            new_entries.append(entry)
            next_id += 1

        history = self._entries + new_entries
        self._write_entries(history)
        self._entries = history
        return [replace(entry) for entry in new_entries]

    def entries(self) -> list[AuditEntry]:
        """Reload the audit history and return a copy of every entry.
        Callers can read or edit those copies without changing the log.
        """

        self._load_entries()
        return [replace(entry) for entry in self._entries]

    def check_capa_state(self, capa: CAPA) -> None:
        """Compare the supplied CAPA with its latest audit entry.
        A different status or implementation timestamp means the caller must reload the CAPA
        before retrying.
        """
        for entry in reversed(self.entries()):
            if entry.entity == Entity.CAPA and entry.entity_id == capa.capa_id:
                if (entry.to_status != capa.status.value
                        or (entry.implemented_at is not None and entry.implemented_at != capa.implemented_at)):
                    raise ConflictError("CAPA has changed. Reload it before retrying.")
                return