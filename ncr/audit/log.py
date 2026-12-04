from dataclasses import replace
from datetime import datetime, timezone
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
            self._entries: List[TransitionLog] = []

    def record_transition(
        self,
        entity: Entity,
        entity_id: UUID,
        from_status: str,
        to_status: str,
        actor: str,
    ) -> TransitionLog:
        """Record a status transition."""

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
        return replace(entry)

    def entries(self) -> List[TransitionLog]:
        """Return copies of all audit entries."""
        return [replace(entry) for entry in self._entries]