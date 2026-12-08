import json
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import pytest

from ncr.capa.capa import create_capa, mark_implemented
from ncr.capa.effectiveness import verify_capa
from ncr.containment.containment import add_containment
from ncr.exceptions import ValidationError
from ncr.intake.ncr import containment_alerts, raise_ncr
from ncr.lifecycle.transitions import close_ncr, transition_ncr
from ncr.models import CapaType, EffectivenessResult, Entity, Method, Role, RootCauseCategory
from ncr.models import Severity, Source, Status
from ncr.rca.rca import add_rca


@pytest.mark.parametrize("needs_rework", [False, True])
def test_critical_intake_through_verified_closure(audit_log, monkeypatch, needs_rework):
    """Run the core workflow from critical intake through closure, with and without rework.
    A failed check requires fresh RCA approval, and the audit history should retain both the
    verification evidence and the closing note.
    """
    class Clock(datetime):
        instant = datetime(2026, 1, 1, tzinfo=timezone.utc)

        @classmethod
        def now(cls, tz):
            """Return the time set by the test in the requested time zone.
            Advancing the test clock lets the workflow reach each verification date.
            """
            return cls.instant.astimezone(tz)

    for module in ("intake.ncr", "rca.rca", "audit.log", "capa.effectiveness"):
        monkeypatch.setattr(f"ncr.{module}.datetime", Clock)

    ncr, alerts = raise_ncr(Source.INCOMING, "Gear", uuid4(), None, Decimal(2),
                            "Diameter outside tolerance", Severity.CRITICAL, "Inspector")
    assert containment_alerts([ncr], Role.QUALITY_MANAGER) == alerts
    assert ncr.status == Status.OPEN
    Clock.instant += timedelta(hours=1)
    containment = add_containment(ncr, "Quarantine gear lot", "Supervisor", Clock.instant)
    transition_ncr(ncr, Status.CONTAINED, "Supervisor", audit_log, containment=containment)
    assert containment_alerts([ncr], Role.QUALITY_MANAGER) == []
    transition_ncr(ncr, Status.INVESTIGATING, "Engineer", audit_log)

    def approve(causes):
        """Approve a 5-Why analysis for the NCR under test using the supplied causes.
        Use the same engineer and root cause category for both rounds.
        """
        return add_rca(ncr, Method.FIVE_WHY, "Two oversized gears", causes,
                       RootCauseCategory.MACHINE, "Engineer", Role.QUALITY_ENGINEER)

    rca = approve(["Tool wore", "No wear check", "Missing inspection step"])
    capa = create_capa(rca, CapaType.CORRECTIVE, "Inspect tool", "Supervisor", Clock.instant.date())
    transition_ncr(ncr, Status.CAPA_OPEN, "Engineer", audit_log, rca=rca, capa=capa)
    capa = mark_implemented(capa, Clock.instant, "Supervisor", audit_log, rca=rca)
    Clock.instant += timedelta(days=90)

    if needs_rework:
        capa = verify_capa(ncr, capa, EffectivenessResult.NOT_EFFECTIVE, "inspection-1",
                           "Supervisor", audit_log)
        assert ncr.status == Status.INVESTIGATING
        with pytest.raises(ValidationError, match="new RCA approval"):
            transition_ncr(ncr, Status.CAPA_OPEN, "Engineer", audit_log, rca=rca, capa=capa)
        with pytest.raises(ValidationError, match="new RCA approval"):
            mark_implemented(capa, Clock.instant, "Supervisor", audit_log, ncr=ncr, rca=rca)
        assert audit_log.entries()[-1].to_status == Status.INVESTIGATING.value
        Clock.instant += timedelta(days=1)
        rca = approve(["Gauge drifted", "Wrong reference", "Missing calibration step"])
        capa = mark_implemented(capa, Clock.instant, "Supervisor", audit_log, ncr=ncr, rca=rca)
        Clock.instant += timedelta(days=90)

    capa = verify_capa(ncr, capa, EffectivenessResult.EFFECTIVE, "inspection-final",
                       "Supervisor", audit_log)
    close_ncr(ncr, containment=containment, rca=rca, capas=[capa], closing_note="Tolerance restored",
              actor="Manager", actor_role=Role.QUALITY_MANAGER, audit_log=audit_log)
    assert ncr.status == Status.CLOSED
    entries = audit_log.entries()
    assert entries[-1].closing_note == "Tolerance restored"
    evidence = [entry.evidence_ref for entry in entries if entry.effectiveness_result]
    assert evidence == (["inspection-1", "inspection-final"] if needs_rework else ["inspection-final"])
    states = [entry.to_status for entry in entries if entry.entity == Entity.NCR]
    expected = ["contained", "investigating", "capa_open", "verifying"]
    if needs_rework:
        expected += ["investigating", "capa_open", "verifying"]
    assert states == expected + ["closed"]


def test_application_save_commits_records_and_audit_together(
    sample_ncr, sample_rca, sample_capa, audit_log, monkeypatch, tmp_path, capsys
):
    """Simulate a failed workspace save during CAPA verification and then retry.
    A reload should show either the original records or the completed changes with their audit
    history, evidence, and closing note.
    """
    from ncr import application as app, storage
    from ncr.models import CapaStatus, Containment

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    sample_ncr.detected_at -= timedelta(days=100)
    sample_ncr.status = Status.CAPA_OPEN
    sample_rca.approved_at = sample_ncr.detected_at + timedelta(days=1)
    sample_capa.status = CapaStatus.IMPLEMENTED
    sample_capa.implemented_at = sample_ncr.detected_at + timedelta(days=2)
    sample_capa.effectiveness_check_due = sample_capa.implemented_at.date() + timedelta(days=90)
    containment = Containment(
        sample_ncr.ncr_id, "Isolated parts", "Handler",
        sample_ncr.detected_at + timedelta(hours=1), True,
    )
    legacy_records = {
        "ncrs": [sample_ncr],
        "capas": [sample_capa],
        "rcas": [sample_rca],
        "containments": [containment],
    }
    for group, records in legacy_records.items():
        path = tmp_path / f"{group}.json"
        path.write_text(json.dumps([asdict(record) for record in records], default=str), encoding="utf-8")
    initial_entry = audit_log.record_transition(
        Entity.CAPA, sample_capa.capa_id, "open", "implemented", "Handler"
    )
    snapshot = tmp_path / "workspace.json"
    original = app.ApplicationState.load()
    assert original.ncrs == [sample_ncr]
    assert original.capas == [sample_capa]
    assert original.audit_log.entries() == [initial_entry]
    assert not snapshot.exists()
    original.save()
    previous_data = snapshot.read_bytes()

    def fail_replace(path, target):
        """Raise an error when the workspace draft would replace the saved file.
        This tests the same path an ordinary file write failure would take.
        """
        raise OSError("simulated save failure")

    values = dict(capa_id=str(sample_capa.capa_id), result="effective", evidence="QC-42", actor="Handler")
    with monkeypatch.context() as context:
        context.setattr(Path, "replace", fail_replace)
        app.run_operation(app.handle_effectiveness_verify, **values)
        assert "simulated save failure" in capsys.readouterr().out

    assert snapshot.read_bytes() == previous_data
    restored = app.ApplicationState.load()
    assert restored.ncrs[0].status == Status.CAPA_OPEN
    assert restored.capas[0].status == CapaStatus.IMPLEMENTED
    assert restored.audit_log.entries() == [initial_entry]

    app.run_operation(app.handle_effectiveness_verify, **values)
    app.run_operation(
        app.handle_lifecycle_close, ncr_id=str(sample_ncr.ncr_id), actor="Manager",
        actor_role=Role.QUALITY_MANAGER.value, closing_note="Inspected and released.",
    )
    restored = app.ApplicationState.load()
    assert restored.ncrs[0].status == Status.CLOSED
    assert restored.capas[0].status == CapaStatus.VERIFIED
    entries = restored.audit_log.entries()
    assert [entry.to_status for entry in entries] == ["implemented", "verifying", "verified", "closed"]
    assert entries[-2].evidence_ref == "QC-42"
    assert entries[-1].closing_note == "Inspected and released."


@pytest.mark.parametrize("invalid_flag", ["false", 1])
def test_load_rejects_invalid_saved_hold_flag(sample_ncr, tmp_path, monkeypatch, invalid_flag):
    """Try to load a containment hold saved as text or a number.
    Only a JSON boolean can represent whether the material is on hold.
    """
    from ncr import application, storage
    from ncr.exceptions import PersistenceError

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    path = tmp_path / "workspace.json"
    workspace = {
        "ncrs": [asdict(sample_ncr)],
        "containments": [
            {
                "ncr_id": str(sample_ncr.ncr_id),
                "action": "Isolate",
                "owner": "Handler",
                "done_at": None,
                "lot_hold": invalid_flag,
            },
        ],
        "rcas": [],
        "capas": [],
        "audit": [],
    }
    saved_json = json.dumps(workspace, default=str)
    path.write_text(saved_json, encoding="utf-8")

    with pytest.raises(PersistenceError, match="Lot hold must be a boolean"):
        application.ApplicationState.load()
    assert path.read_text(encoding="utf-8") == saved_json


def test_cli_retries_invalid_lot_and_saves_critical_ncr(tmp_path, monkeypatch, capsys, audit_log):
    """Raise a critical NCR after entering an invalid menu choice, lot ID, and number format.
    The menu should let the user correct each input and save an open report with a serial number.
    """
    from ncr import application, cli, storage

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    answers = iter([
        "9", "1", "1", "1", "Gear",
        "invalid-lot", "", "", "GEAR-12",
        "two", "2", "Surface damage", "3", "Inspector",
        "", "0", "0",
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    cli.main()

    output = capsys.readouterr().out
    assert "Invalid option." in output
    assert "Enter a valid UUID." in output
    assert "Enter a valid decimal number." in output
    assert "To: Quality Manager" in output
    state = application.ApplicationState.load()
    assert len(state.ncrs) == 1
    assert state.ncrs[0].serial_no == "GEAR-12"
    assert state.ncrs[0].status == Status.OPEN
    assert state.containments == []


@pytest.mark.parametrize(("serial_no", "quantity", "message"), [
    ("GEAR-12", "0", "Quantity must be a positive number."),
    ("", "2", "Either lot ID or serial number must be provided."),
])
def test_cli_displays_core_intake_errors(tmp_path, monkeypatch, capsys, audit_log,
                                        serial_no, quantity, message):
    """Submit input the CLI can read but the core rejects.
    The CLI should show the core error and leave the workspace empty.
    """
    from ncr import application, cli, storage

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    answers = iter([
        "1", "1", "1", "Gear",
        "", serial_no, quantity, "Surface damage", "3", "Inspector",
        "", "0", "0",
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    cli.main()

    assert message in capsys.readouterr().out
    assert application.ApplicationState.load().ncrs == []
