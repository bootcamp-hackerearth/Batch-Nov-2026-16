"""JSON persistence for the NCR and CAPA management system."""
import json
from dataclasses import asdict
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from pathlib import Path
from uuid import UUID
from ncr.audit.log import AuditEntry, AuditLog
from ncr.exceptions import PersistenceError
from ncr.models import (
    CAPA,
    NCR,
    RCA,
    Containment,
    CapaStatus,
    CapaType,
    EffectivenessResult,
    Method,
    RootCauseCategory,
    Severity,
    Source,
    Status,
)

DATA_DIR = Path(__file__).with_name("data")

RECORD_GROUPS = ("ncrs", "containments", "rcas", "capas")

class OperationAuditLog(AuditLog):
    """Keep audit entries in memory until the application saves the whole operation."""

    def __new__(cls, entries: list[AuditEntry] | None = None):
        """Create a separate in-memory audit log for each application operation.
        The file-backed audit log uses one shared instance, so each operation needs its own here.
        """
        return object.__new__(cls)

    def __init__(self, entries: list[AuditEntry] | None = None) -> None:
        """Start with a copy of the supplied audit entries.
        If no entries are supplied, start with an empty list.
        """
        self._entries = list(entries or [])

    def _load_entries(self) -> None:
        """Keep the entries already loaded for this operation.
        The application reads the workspace before constructing this log.
        """
        pass

    def _write_entries(self, entries: list[AuditEntry]) -> None:
        """Leave file saving to the application.
        The workspace write saves these audit entries together with the records they refer to.
        """
        pass

def load_workspace() -> dict[str, list[dict]]:
    """Read the complete workspace once, using the older files on the first load.
    If the combined file is missing, read the older files until the first save.
    """
    path = DATA_DIR / "workspace.json"
    try:
        if not path.exists():
            records = {}
            for group in RECORD_GROUPS:
                old_file = DATA_DIR / f"{group}.json"
                text = old_file.read_text(encoding="utf-8").strip() if old_file.exists() else ""
                records[group] = _record_list(json.loads(text) if text else [], group)
            records["audit"] = AuditLog.serialize_entries(AuditLog().entries())
            return records

        with path.open(encoding="utf-8") as file:
            workspace = json.load(file)
        if not isinstance(workspace, dict):
            raise ValueError("The workspace must contain groups of records.")
        return {
            group: _record_list(workspace[group], group)
            for group in RECORD_GROUPS + ("audit",)
        }
    except (OSError, ValueError, KeyError) as error:
        raise PersistenceError(f"Could not read the saved workspace. {error}") from error

def _record_list(value: object, group: str) -> list[dict]:
    """Check that a saved group contains a list of dictionaries.
    Reject malformed data before the caller tries to build model objects.
    """
    if not isinstance(value, list) or any(not isinstance(record, dict) for record in value):
        raise ValueError(f"The {group} group must be a list of records.")
    return value

def save_workspace(
    ncrs: list[NCR],
    containments: list[Containment],
    rcas: list[RCA],
    capas: list[CAPA],
    audit_log: AuditLog,
) -> None:
    """Save NCRs, containment records, RCAs, CAPAs, and audit history in one JSON file.
    Keeping them in one write means a failed save preserves the previous set of records.
    """
    data = {
        "ncrs": [asdict(record) for record in ncrs],
        "containments": [asdict(record) for record in containments],
        "rcas": [asdict(record) for record in rcas],
        "capas": [asdict(record) for record in capas],
        "audit": audit_log.serialize_entries(audit_log.entries()),
    }
    try:
        _atomic_write(DATA_DIR / "workspace.json", json.dumps(data, indent=4, default=_json_default))
    except (OSError, TypeError, ValueError) as error:
        raise PersistenceError(f"Could not save the workspace. {error}") from error

def _json_default(value: object) -> str:
    """Convert values such as dates, UUIDs, and decimals to strings for JSON.
    Raise a type error for values this format does not support.
    """
    if isinstance(value, Enum):
        return str(value.value)

    if isinstance(value, (UUID, Decimal, datetime, date)):
        return str(value)

    raise TypeError(f"Unsupported JSON value: {type(value).__name__}")

def _atomic_write(path: Path, content: str) -> None:
    """Write the full content to a draft in the same folder.
    Replace the saved file only after the draft is written.
    """
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)

def load_ncrs(records: list[dict]) -> list[NCR]:
    """Turn saved data into NCR objects.
    Restore saved values through the same models used by the core.
    """
    return [
        NCR(
            ncr_id=UUID(str(record["ncr_id"])),
            source=Source(str(record["source"])),
            item_id=record["item_id"],
            lot_id=(
                UUID(str(record["lot_id"]))
                if record["lot_id"] is not None
                else None
            ),
            serial_no=record["serial_no"],
            quantity=Decimal(str(record["quantity"])),
            severity=Severity(str(record["severity"])),
            description=record["description"],
            status=Status(str(record["status"])),
            repeat_flag=record["repeat_flag"],
            detected_at=datetime.fromisoformat(
                str(record["detected_at"])
            ),
            detected_by=record["detected_by"],
        )
        for record in records
    ]

def load_containments(records: list[dict]) -> list[Containment]:
    """Turn saved data into containment records, including the hold flag and completion time.
    A missing completion time means the action is pending.
    """
    return [
        Containment(
            ncr_id=UUID(str(record["ncr_id"])),
            action=record["action"],
            owner=record["owner"],
            done_at=(
                datetime.fromisoformat(str(record["done_at"]))
                if record["done_at"] is not None
                else None
            ),
            lot_hold=record["lot_hold"],
        )
        for record in records
    ]

def load_rcas(records: list[dict]) -> list[RCA]:
    """Rebuild RCA records with their cause chains and approval details.
    Restore saved values through the same models used by the core.
    """
    return [
        RCA(
            ncr_id=UUID(str(record["ncr_id"])),
            method=Method(str(record["method"])),
            problem_statement=record["problem_statement"],
            cause_chain=record["cause_chain"],
            root_cause_category=RootCauseCategory(
                str(record["root_cause_category"])
            ),
            approved_by=record["approved_by"],
            approved_at=datetime.fromisoformat(
                str(record["approved_at"])
            ),
        )
        for record in records
    ]

def load_capas(records: list[dict]) -> list[CAPA]:
    """Rebuild CAPA records with their due dates, implementation time, and current verification
    details.
    A CAPA can have no result or evidence yet.
    """
    return [
        CAPA(
            capa_id=UUID(str(record["capa_id"])),
            ncr_id=UUID(str(record["ncr_id"])),
            type=CapaType(str(record["type"])),
            action=record["action"],
            owner=record["owner"],
            due_date=date.fromisoformat(str(record["due_date"])),
            status=CapaStatus(str(record["status"])),
            implemented_at=(
                datetime.fromisoformat(str(record["implemented_at"]))
                if record["implemented_at"] is not None
                else None
            ),
            effectiveness_check_due=date.fromisoformat(
                str(record["effectiveness_check_due"])
            ),
            effectiveness_result=(
                EffectivenessResult(str(record["effectiveness_result"]))
                if record["effectiveness_result"] is not None
                else None
            ),
            evidence_ref=record["evidence_ref"],
        )
        for record in records
    ]
