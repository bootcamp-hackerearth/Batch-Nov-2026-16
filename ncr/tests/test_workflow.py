import json
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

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
    alert, = containment_alerts([ncr], Role.QUALITY_MANAGER)
    assert alert.startswith("CRITICAL NCR AWAITING CONTAINMENT\n")
    assert str(ncr.ncr_id) in alert
    assert "NCR CREATED SUCCESSFULLY" in alerts[0]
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
    """Recover from an invalid lot ID without asking for the serial number twice.
    After switching to a serial number, require it before asking for the rest of the report.
    """
    from ncr import application, cli, storage

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    answers = iter([
        "menu", "9", "1", "1", "1", "Gear",
        "LOT47", "", "", "GEAR-12",
        "two", "2", "  ", "Surface damage", "3", "Inspector",
        "0", "0",
    ])
    prompts = []

    def read_answer(prompt):
        """Record the prompt and return the next scripted answer.
        The prompt order tells us whether the form stayed on the field that needed correction.
        """
        prompts.append(prompt)
        return next(answers)

    monkeypatch.setattr("builtins.input", read_answer)

    cli.main()

    output = capsys.readouterr().out
    assert "To: Quality Manager" in output
    start = prompts.index("Item ID: ")
    assert prompts[start:start + 9] == [
        "Item ID: ",
        "Lot UUID (Enter to use a serial number): ",
        "Invalid lot UUID. Enter a valid UUID (Enter to use a serial number): ",
        "Serial number: ",
        "Serial number is required: ",
        "Quantity (positive decimal number): ",
        "Enter the quantity as a decimal number: ",
        "Description: ",
        "Description is required: ",
    ]
    assert prompts[1:3] == ["Invalid option. Enter one of the numbers above: "] * 2
    assert not any("Press Enter to return" in prompt for prompt in prompts)
    state = application.ApplicationState.load()
    assert len(state.ncrs) == 1
    assert state.ncrs[0].serial_no == "GEAR-12"
    assert state.ncrs[0].status == Status.OPEN
    assert state.containments == []


@pytest.mark.parametrize("quantity", ["0", "NaN"])
def test_cli_displays_core_intake_errors(tmp_path, monkeypatch, capsys, audit_log, quantity):
    """Submit a quantity the CLI can read but the core rejects.
    The CLI should show the core error and leave the workspace empty.
    """
    from ncr import application, cli, storage

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    answers = iter([
        "1", "1", "1", "Gear",
        "", "GEAR-12", quantity, "Surface damage", "3", "Inspector",
        "0", "0",
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    cli.main()

    assert "Quantity must be a positive number." in capsys.readouterr().out
    assert application.ApplicationState.load().ncrs == []


@pytest.mark.parametrize("serial_no", [None, "SER-47"])
def test_lot_can_be_used_with_or_without_a_serial(monkeypatch, serial_no):
    """Enter a valid lot UUID and then supply or skip the serial number.
    The form should return the lot and preserve a serial number when one is entered.
    """
    from ncr.cli import ask_affected_material

    lot_id = uuid4()
    answers = iter([str(lot_id), serial_no or ""])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    assert ask_affected_material() == (lot_id, serial_no)


@pytest.fixture
def use_cli(tmp_path, monkeypatch, capsys, audit_log):
    """Run scripted CLI sessions against a temporary workspace.
    Return the prompts and results, and check that the menu used every answer.
    """
    from ncr import cli, storage

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)

    def session(answers):
        """Feed one list of answers to the CLI.
        Read the terminal output after the CLI returns.
        """
        inputs = iter(answers)

        def read_answer(prompt):
            """Display the prompt and return the next test answer.
            This lets the test check the prompt and the operation output together.
            """
            print(prompt, end="")
            return next(inputs)

        monkeypatch.setattr("builtins.input", read_answer)
        cli.main()
        assert next(inputs, None) is None
        return capsys.readouterr().out

    return session


@pytest.mark.parametrize("needs_rework", [False, True])
def test_cli_workflow_from_intake_to_closure(use_cli, monkeypatch, needs_rework):
    """Walk through all seven CLI sections, with and without a failed effectiveness check.
    Verify that a blocked action leaves the prior state intact and that eligible records close.
    """
    from ncr import application
    from ncr.capa import effectiveness
    from ncr.models import CapaStatus

    use_cli(["1", "1", "1", "ITEM-0891", "", "SER-47", "50", "Cracked housing",
             "3", "Reporter", "0", "0"])
    ncr_id = str(application.ApplicationState.load().ncrs[0].ncr_id)

    output = use_cli(["1", "2", "3", ncr_id, "0", "0"])
    assert "ITEM-0891" in output
    assert "Containment: not recorded" in output

    output = use_cli([
        "2",
        "4",
        "3", ncr_id,
        "1", ncr_id, "Check affected material", "Handler", "2", "2",
        "3", ncr_id,
        "2",
        "1", ncr_id, "Isolate material", "Handler", "1", "2", "Handler",
        "1", ncr_id, "Isolate material", "Handler", "1", "1", "Handler",
        "3", ncr_id,
        "0", "0",
    ])
    assert "CRITICAL NCR AWAITING CONTAINMENT" in output
    assert "NCR CREATED SUCCESSFULLY" not in output
    assert "CONTAINMENT PENDING" in output
    assert "No containment recorded. Deadline:" in output
    assert "Containment is already completed." in output
    assert "Confirm the affected material is held" in output
    assert application.ApplicationState.load().ncrs[0].status == Status.CONTAINED

    output = use_cli([
        "3", "1", ncr_id, "Engineer",
        "2", ncr_id, "1", "Housing cracked", "three", "2", "3",
        "Tool wore", "Check missed", "Step omitted",
        "2", "Engineer", "1", "0", "0",
    ])
    assert "Enter the number of causes as a whole number" in output
    assert "Enter at least 3 causes" in output
    today = datetime.now(timezone.utc).date().isoformat()
    output = use_cli(["4", "1", ncr_id, "1", "Check tools", "Handler", "tomorrow", today,
                      "Engineer", "2", "0", "0"])
    assert "Due date needs the YYYY-MM-DD format" in output
    assert "Effectiveness check due: after implementation" in output
    capa_id = str(application.ApplicationState.load().capas[0].capa_id)
    output = use_cli(["1", "3", ncr_id, "0", "0"])
    assert "material on hold yes" in output
    assert "RCA: 5why" in output
    assert "CAPAs: 1" in output
    assert capa_id in output
    output = use_cli(["4", "3", capa_id, "Handler", "invalid timestamp", "2026-01-01T12:00", "",
                      "4", capa_id, "0", "0"])
    assert "Invalid time. Enter an ISO 8601 timestamp with a time zone" in output
    assert "Include a time zone, such as +00:00" in output
    assert "does not currently require escalation" in output

    output = use_cli(["5", "1", capa_id, "1", "QC-47", "Handler", "0", "0"])
    assert "Effectiveness check is not due yet" in output
    assert application.ApplicationState.load().capas[0].status == CapaStatus.IMPLEMENTED

    class Later(datetime):
        @classmethod
        def now(cls, tz=None):
            """Move the verification clock past the 90-day observation period.
            Other parts of the test keep using the actual time.
            """
            return datetime.now(tz) + timedelta(days=91)

    monkeypatch.setattr(effectiveness, "datetime", Later)
    if needs_rework:
        output = use_cli(["5", "1", capa_id, "2", "QC-failed", "Handler", "0", "0"])
        assert "NCR REOPENED FOR INVESTIGATION" in output
        state = application.ApplicationState.load()
        assert state.ncrs[0].status == Status.INVESTIGATING
        assert state.capas[0].status == CapaStatus.IN_PROGRESS
        output = use_cli(["4", "3", capa_id, "Handler", "", "0", "0"])
        assert "A new RCA approval is required after reopening" in output
        use_cli([
            "3", "2", ncr_id, "2", "Rework investigation", "1", "Calibration missed",
            "2", "Engineer", "1", "0", "0",
        ])
        use_cli(["4", "3", capa_id, "Handler", "", "0", "0"])

    use_cli(["5", "1", capa_id, "1", "QC-47", "Handler", "0", "0"])
    output = use_cli(["1", "4", ncr_id, "Engineer", "1", "Attempted closure.", "0", "0"])
    assert "actor is not the quality manager" in output
    assert application.ApplicationState.load().ncrs[0].status == Status.VERIFYING

    output = use_cli(["1", "4", ncr_id, "Manager", "2", "Verified and released.",
                      "0", "0"])
    assert "successfully closed" in output

    output = use_cli(["6", "1", "2", "3", "4", "0", "7", "1", "2", "3", "0", "0"])
    assert "No overdue containment records" in output
    assert "No repeat NCRs found" in output
    assert "No reminders or escalations" in output
    assert "No critical NCRs awaiting containment" in output
    assert "Closing note: Verified and released." in output
    assert "Evidence: QC-47" in output
    saved = application.ApplicationState.load()
    assert saved.ncrs[0].status == Status.CLOSED
    assert saved.capas[0].status == CapaStatus.VERIFIED
    if needs_rework:
        assert "Evidence: QC-failed" in output


@pytest.mark.parametrize("source", list(Source))
@pytest.mark.parametrize("severity", list(Severity))
@pytest.mark.parametrize("material", ["lot", "serial", "both"])
def test_cli_intake_combinations(use_cli, source, severity, material):
    """Try every source and severity with each supported material identifier choice.
    The saved report should preserve the inputs and only critical reports should alert.
    """
    from ncr.application import ApplicationState

    lot_id = uuid4() if material != "serial" else None
    serial_no = "SER-0891" if material != "lot" else None
    output = use_cli([
        "1", "1", str(list(Source).index(source) + 1), "ITEM-0891",
        str(lot_id) if lot_id else "", serial_no or "", "2", "Damaged",
        str(list(Severity).index(severity) + 1), "Reporter", "0", "0",
    ])
    state = ApplicationState.load()
    report, = state.ncrs
    assert (report.source, report.severity, report.lot_id, report.serial_no) == (
        source, severity, lot_id, serial_no,
    )
    assert report.status == Status.OPEN and not state.containments
    assert ("To: Quality Manager" in output) == (severity == Severity.CRITICAL)


@pytest.mark.parametrize("severity", list(Severity))
@pytest.mark.parametrize("has_lot", [False, True])
@pytest.mark.parametrize("on_hold", [False, True])
@pytest.mark.parametrize("complete", [False, True])
def test_cli_containment_combinations(use_cli, sample_ncr, severity, has_lot, on_hold, complete):
    """Try pending and complete containment for every severity, hold, and identifier combination.
    Rejected combinations should save nothing, while accepted ones should keep the right hold and status.
    """
    from ncr.application import ApplicationState

    report = replace(
        sample_ncr, severity=severity,
        lot_id=sample_ncr.lot_id if has_lot else None,
        serial_no=None if has_lot else "SER-0891",
    )
    ApplicationState(ncrs=[report]).save()
    answers = ["2", "1", str(report.ncr_id), "Isolate", "Handler",
               "1" if complete else "2", "1" if on_hold else "2"]
    if complete:
        answers.append("Handler")
    output = use_cli(answers + ["0", "0"])
    state = ApplicationState.load()

    if severity == Severity.CRITICAL and complete and not has_lot and not on_hold:
        assert "Confirm the affected material is held" in output
        assert state.ncrs[0].status == Status.OPEN
        assert state.containments == []
        assert state.audit_log.entries() == []
    else:
        assert "CONTAINMENT SAVED" in output
        assert state.ncrs[0].status == (Status.CONTAINED if complete else Status.OPEN)
        containment, = state.containments
        assert containment.lot_hold == (on_hold or (severity == Severity.CRITICAL and has_lot))
        assert (containment.done_at is not None) == complete


def test_cli_empty_workspace_returns_before_asking_for_record_details(use_cli, tmp_path):
    """Try record actions and reports when the workspace is empty.
    The CLI should return to the menu without asking for IDs or writing a file.
    """
    output = use_cli([
        "1", "2", "3", "4", "0", "2", "1", "2", "3", "4", "0", "3", "1", "2", "0",
        "4", "1", "2", "3", "4", "0", "5", "1", "0",
        "6", "1", "2", "3", "4", "0", "7", "1", "2", "3", "0", "0",
    ])
    for message in (
        "No NCR records found.", "No CAPA records found.", "No containment records found.",
        "No critical NCRs awaiting containment.", "No overdue containment records.",
        "No repeat NCRs found.", "No reminders or escalations.", "No audit entries found.",
    ):
        assert message in output
    assert "ID (full UUID" not in output
    assert not (tmp_path / "workspace.json").exists()


def test_cli_retries_unknown_and_ambiguous_ids_or_goes_back(use_cli, sample_ncr):
    """Try short, missing, overlapping, and uppercase NCR prefixes.
    Only a unique match should open the record, and zero should return to the menu.
    """
    from ncr.application import ApplicationState

    first = replace(sample_ncr, ncr_id=UUID("abcd0000-0000-0000-0000-000000000001"), item_id="FIRST")
    second = replace(sample_ncr, ncr_id=UUID("abcd1000-0000-0000-0000-000000000002"), item_id="SECOND")
    ApplicationState(ncrs=[first, second]).save()
    output = use_cli(["1", "3", "abc", "9999", "abcd", "ABCD1", "4", "0", "0", "0"])
    assert "Enter at least the first 4 characters" in output
    assert "NCR 9999 not found." in output
    assert "matches more than one record." in output
    assert "Item ID: SECOND" in output
    assert "Actor (person performing the closure)" not in output


def test_cli_reports_show_populated_data(use_cli, sample_ncr, sample_capa, tmp_path):
    """Open overdue, repeat, reminder, and audit reports with records to show.
    Each view should display its own data without changing the saved workspace.
    """
    from ncr.application import ApplicationState
    from ncr.models import CapaStatus, Containment

    now = datetime.now(timezone.utc)
    ncr = replace(sample_ncr, detected_at=now - timedelta(days=200), repeat_flag=True)
    without_containment = replace(ncr, ncr_id=uuid4(), item_id="UNCONTAINED", repeat_flag=False)
    containment = Containment(ncr.ncr_id, "Isolate", "Handler", None, False)
    open_capa = replace(sample_capa, due_date=now.date() - timedelta(days=1))
    implemented_capa = replace(sample_capa, capa_id=uuid4(), status=CapaStatus.IMPLEMENTED,
                               implemented_at=now - timedelta(days=91),
                               effectiveness_check_due=now.date())
    state = ApplicationState(
        ncrs=[ncr, without_containment], containments=[containment], capas=[open_capa, implemented_capa],
    )
    state.audit_log.record_transition(Entity.NCR, ncr.ncr_id, "open", "contained", "NCR Actor")
    state.audit_log.record_transition(Entity.CAPA, implemented_capa.capa_id, "open", "implemented",
                                      "CAPA Actor")
    state.save()
    workspace = tmp_path / "workspace.json"
    original = workspace.read_bytes()

    output = use_cli(["6", "1", "2", "3", "0", "0"])
    assert "OVERDUE CONTAINMENT REPORT" in output
    assert "UNCONTAINED" in output and "Containment: Not created" in output
    assert "SYSTEMIC REVIEW REPORT" in output
    assert "CONTAINMENT OVERDUE" in output
    assert "ESCALATION:" in output
    assert "Effectiveness check for CAPA" in output
    escalation = use_cli(["4", "4", str(open_capa.capa_id), "0", "0"])
    assert "ESCALATION:" in escalation and str(open_capa.capa_id) in escalation
    ncr_only = use_cli(["7", "2", "0", "0"])
    capa_only = use_cli(["7", "3", "0", "0"])
    assert "NCR Actor" in ncr_only and "CAPA Actor" not in ncr_only
    assert "CAPA Actor" in capa_only and "NCR Actor" not in capa_only
    assert workspace.read_bytes() == original


@pytest.mark.parametrize(("action_type", "limit"), [(CapaType.CORRECTIVE, 30), (CapaType.PREVENTIVE, 60)])
def test_cli_capa_deadlines_for_both_types(use_cli, sample_ncr, sample_rca, action_type, limit):
    """Try the last allowed due date and one day later for each CAPA type.
    The core should reject the late date and accept both a first and a later action on the deadline.
    """
    from ncr.application import ApplicationState

    sample_ncr.status = Status.INVESTIGATING
    ApplicationState(ncrs=[sample_ncr], rcas=[sample_rca]).save()
    ncr_id = str(sample_ncr.ncr_id)
    type_option = str(list(CapaType).index(action_type) + 1)
    deadline = sample_rca.approved_at.date() + timedelta(days=limit)
    late = (deadline + timedelta(days=1)).isoformat()

    failed = use_cli(["4", "1", ncr_id, type_option, "Adjust", "Owner", late, "Engineer", "0", "0"])
    assert "CAPA due_date cannot be later than" in failed
    state = ApplicationState.load()
    assert state.capas == [] and state.ncrs[0].status == Status.INVESTIGATING

    saved = use_cli([
        "4", "1", ncr_id, type_option, "Adjust", "Owner", deadline.isoformat(), "Engineer",
        "1", ncr_id, type_option, "Check", "Owner", deadline.isoformat(), "Engineer", "0", "0",
    ])
    assert saved.count("CAPA CREATED") == 2
    state = ApplicationState.load()
    assert state.ncrs[0].status == Status.CAPA_OPEN
    assert [(capa.type, capa.due_date) for capa in state.capas] == [(action_type, deadline)] * 2


def test_cli_closure_waits_for_every_capa(use_cli, sample_ncr, sample_rca, sample_capa):
    """Verify one of two CAPAs and try to close the NCR while the other is pending.
    The remaining CAPA must be implemented and verified before closure can succeed.
    """
    from ncr.application import ApplicationState
    from ncr.models import CapaStatus, Containment

    now = datetime.now(timezone.utc)
    sample_ncr.detected_at = now - timedelta(days=100)
    sample_ncr.status = Status.CAPA_OPEN
    sample_rca.approved_at = now - timedelta(days=99)
    implemented_at = now - timedelta(days=91)
    first = replace(sample_capa, status=CapaStatus.IMPLEMENTED, implemented_at=implemented_at,
                    effectiveness_check_due=now.date())
    second = replace(sample_capa, capa_id=uuid4(), action="Add a second inspection")
    ApplicationState(
        ncrs=[sample_ncr], rcas=[sample_rca], capas=[first, second],
        containments=[Containment(sample_ncr.ncr_id, "Isolated lot", "Handler",
                                  sample_ncr.detected_at + timedelta(hours=1), True)],
    ).save()
    ncr_id = str(sample_ncr.ncr_id)
    first_id, second_id = str(first.capa_id), str(second.capa_id)

    use_cli(["5", "1", first_id, "1", "QC-first", "Handler", "0", "0"])
    duplicate = use_cli(["5", "1", first_id, "1", "QC-duplicate", "Handler", "0", "0"])
    assert "Effectiveness result has already been recorded" in duplicate
    blocked = use_cli(["1", "4", ncr_id, "Manager", "2", "Ready to close", "0", "0"])
    assert "CAPAs not all verified effective" in blocked
    state = ApplicationState.load()
    assert state.ncrs[0].status == Status.VERIFYING
    assert [capa.status for capa in state.capas] == [CapaStatus.VERIFIED, CapaStatus.OPEN]

    use_cli(["4", "3", second_id, "Handler", implemented_at.isoformat(), "0", "0"])
    use_cli(["5", "1", second_id, "1", "QC-second", "Handler", "0", "0"])
    output = use_cli(["1", "4", ncr_id, "Manager", "2", "Both actions verified", "0", "0"])
    assert "successfully closed" in output
    state = ApplicationState.load()
    assert state.ncrs[0].status == Status.CLOSED
    assert [capa.evidence_ref for capa in state.capas] == ["QC-first", "QC-second"]


def test_cli_reports_bad_storage_and_returns_to_the_menu(use_cli, tmp_path):
    """Try a lookup and a report with a damaged workspace file.
    Each action should show a readable error and preserve the original file.
    """
    path = tmp_path / "workspace.json"
    path.write_text("{invalid", encoding="utf-8")
    output = use_cli(["1", "4", "0", "6", "1", "0", "0"])
    assert output.count("Could not read the saved workspace.") == 2
    assert "Actor (person performing the closure)" not in output
    assert path.read_text(encoding="utf-8") == "{invalid"


@pytest.mark.parametrize(("role_option", "approver", "message"), [
    ("3", "Reviewer", "Only a Quality Engineer can approve an RCA"),
    ("1", "Inspector", "RCA approver cannot be the person who detected the NCR"),
])
def test_cli_rejects_ineligible_rca_approvers(use_cli, sample_ncr, role_option, approver, message):
    """Submit a fishbone analysis with the wrong role or the original reporter as approver.
    The CLI should show the core's reason and leave the investigation without an approved RCA.
    """
    from ncr.application import ApplicationState

    sample_ncr.status = Status.INVESTIGATING
    ApplicationState(ncrs=[sample_ncr]).save()
    output = use_cli([
        "3", "2", str(sample_ncr.ncr_id), "2", "Housing cracked", "1",
        "Insufficient calibration", "2", approver, role_option, "0", "0",
    ])
    assert message in output
    assert ApplicationState.load().rcas == []


def test_cli_shows_repeat_on_rca_approval(use_cli, sample_ncr, sample_rca):
    """Approve an RCA with the same item and root cause as an older open NCR.
    The CLI should report the match and the repeat report should retain both records.
    """
    from ncr.application import ApplicationState

    older = replace(sample_ncr, ncr_id=uuid4(), detected_at=sample_ncr.detected_at - timedelta(days=7))
    sample_ncr.status = Status.INVESTIGATING
    previous_rca = replace(sample_rca, ncr_id=older.ncr_id)
    ApplicationState(ncrs=[sample_ncr, older], rcas=[previous_rca]).save()
    output = use_cli([
        "3", "2", str(sample_ncr.ncr_id), "2", "Housing cracked", "1",
        "Calibration missed", "2", "Engineer", "1", "0", "6", "2", "0", "0",
    ])
    assert "REPEAT NCR DETECTED" in output
    report = output.split("SYSTEMIC REVIEW REPORT", 1)[1]
    assert report.index(str(older.ncr_id)) < report.index(str(sample_ncr.ncr_id))
    assert all(ncr.repeat_flag for ncr in ApplicationState.load().ncrs)


@pytest.mark.parametrize(("has_rca", "status", "message"), [
    (False, Status.INVESTIGATING, "No RCA found for this NCR."),
    (True, Status.CLOSED, "CAPA creation requires an NCR in investigating or capa_open status."),
])
def test_cli_blocks_capa_creation_outside_allowed_workflow(
    use_cli, sample_ncr, sample_rca, has_rca, status, message
):
    """Try to create a CAPA when its approval or NCR stage is missing.
    The CLI should explain why the action was blocked and leave the saved workflow unchanged.
    """
    from ncr.application import ApplicationState

    sample_ncr.status = status
    ApplicationState(ncrs=[sample_ncr], rcas=[sample_rca] if has_rca else []).save()
    output = use_cli([
        "4", "1", str(sample_ncr.ncr_id), "1", "Check tools", "Owner",
        sample_rca.approved_at.date().isoformat(), "Engineer", "0", "0",
    ])
    assert message in output
    state = ApplicationState.load()
    assert state.capas == [] and state.ncrs[0].status == status
