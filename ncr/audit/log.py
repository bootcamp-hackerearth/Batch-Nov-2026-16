import json
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import List
from uuid import UUID
from ncr.models import Entity, TransitionLog

class AuditLog:
    """
    Singleton append-only audit trail (F-08).
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if not hasattr(self, "_entries"):
            self._storage_path = Path(__file__).with_name(
                "transition_log.json"
            )
            self._entries: List[TransitionLog] = []
            self._load_entries()

    def _load_entries(self) -> None:
        """Load existing audit entries from the JSON file."""

        if not self._storage_path.exists():
            return

        with self._storage_path.open("r", encoding="utf-8") as file:
            content = file.read().strip()

        if not content:
            self._entries = []
            return

        data = json.loads(content)

        self._entries = [
            TransitionLog(
                id=entry["id"],
                entity=Entity(entry["entity"]),
                entity_id=UUID(entry["entity_id"]),
                from_status=entry["from_status"],
                to_status=entry["to_status"],
                actor=entry["actor"],
                at=datetime.fromisoformat(entry["at"]),
            )
            for entry in data
        ]

    def _save_entries(self) -> None:
        """Save audit entries to the JSON file."""

        data = [
            {
                "id": entry.id,
                "entity": entry.entity.value,
                "entity_id": str(entry.entity_id),
                "from_status": entry.from_status,
                "to_status": entry.to_status,
                "actor": entry.actor,
                "at": entry.at.isoformat(),
            }
            for entry in self._entries
        ]

        with self._storage_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def record_transition(
        self,
        entity: Entity,
        entity_id: UUID,
        from_status: str,
        to_status: str,
        actor: str,
    ) -> TransitionLog:
        """Record and persist a status transition."""

        if not actor.strip():
            raise ValueError("actor cannot be empty")

        entry = TransitionLog(
            id=len(self._entries) + 1,
            entity=entity,
            entity_id=entity_id,
            from_status=from_status,
            to_status=to_status,
            actor=actor,
            at=datetime.now(timezone.utc),
        )

        self._entries.append(entry)
        self._save_entries()

        return replace(entry)

    def entries(self) -> List[TransitionLog]:
        """Return copies of all audit records."""

        return [replace(entry) for entry in self._entries]