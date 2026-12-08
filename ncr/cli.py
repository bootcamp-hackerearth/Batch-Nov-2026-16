"""Interactive CLI for the NCR and CAPA management system.

Run from the repository root:

    python -m ncr.cli
"""
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import UUID
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ncr.application import (
    ApplicationState,
    MIN_ID_LENGTH,
    find_id,
    handle_audit_view,
    handle_capa_create,
    handle_capa_escalate,
    handle_capa_implement,
    handle_capa_list,
    handle_containment_add,
    handle_containment_list,
    handle_containment_reminder,
    handle_effectiveness_verify,
    handle_investigation_add_rca,
    handle_investigation_start,
    handle_lifecycle_close,
    handle_ncr_create,
    handle_ncr_list,
    handle_ncr_show,
    handle_overdue_containment,
    handle_quality_alerts,
    handle_reminders,
    handle_repeat_report,
    run_operation,
)
from ncr.exceptions import DomainError
from ncr.models import CapaType, EffectivenessResult, Entity, Method, Role, RootCauseCategory, Severity, Source
from ncr.rca.rca import FIVE_WHY_MIN_CAUSES

# INPUT HELPERS
def ask(prompt: str) -> str:
    """Prompt for a required text value.
    Strip surrounding spaces and ask again if the answer is blank.
    """
    question = prompt
    while True:
        value = input(f"{question}: ").strip()
        if value:
            return value
        question = f"{prompt} is required"

def ask_optional(prompt: str, skip_hint: str = "Enter to skip") -> str | None:
    """Prompt for text the user can skip.
    Return None when the user presses Enter without entering a value.
    """
    value = input(f"{prompt} ({skip_hint}): ").strip()
    return value or None

def choose_option(title: str, labels: list[str], exit_label: str | None = None) -> int:
    """Print numbered options and ask for a valid choice.
    Menus can add a Back or Exit option at number zero.
    """
    print(f"\n{title}")
    for number, label in enumerate(labels, start=1):
        print(f"{number}. {label}")
    if exit_label is not None:
        print(f"0. {exit_label}")

    prompt = "\nSelect an option"
    while True:
        value = input(f"{prompt}: ").strip()
        try:
            number = int(value)
        except ValueError:
            number = -1
        if 1 <= number <= len(labels) or (number == 0 and exit_label is not None):
            return number
        prompt = "Invalid option. Enter one of the numbers above"

def ask_choice(prompt: str, choices: list[str]) -> str:
    """Ask the user to pick a field value from a numbered list.
    Return the value itself for the application to use.
    """
    return choices[choose_option(prompt, choices) - 1]

def ask_yes_no(prompt: str) -> bool:
    """Show Yes and No as numbered choices.
    Return True for Yes and False for No.
    """
    return ask_choice(prompt, ["Yes", "No"]) == "Yes"

def ask_quantity() -> Decimal:
    """Read the quantity as a decimal number.
    The core checks whether the quantity is valid for an NCR.
    """
    prompt = "Quantity (positive decimal number)"
    while True:
        try:
            return Decimal(input(f"{prompt}: ").strip())
        except InvalidOperation:
            prompt = "Enter the quantity as a decimal number"

def ask_date(prompt: str) -> date:
    """Ask for a calendar date in the displayed YYYY-MM-DD format.
    Keep asking if the date cannot be read.
    """
    question = f"{prompt} (YYYY-MM-DD)"
    while True:
        try:
            return date.fromisoformat(input(f"{question}: ").strip())
        except ValueError:
            question = f"{prompt} needs the YYYY-MM-DD format"

def ask_implementation_time() -> datetime | None:
    """Read an implementation timestamp with a time zone.
    An empty answer lets the application use the current time.
    """
    prompt = "Implementation time"
    hint = "e.g. 2026-12-15T10:30:00+00:00, or Enter for now"
    while True:
        value = ask_optional(prompt, hint)
        if value is None:
            return None
        try:
            timestamp = datetime.fromisoformat(value)
        except ValueError:
            prompt = "Invalid time. Enter an ISO 8601 timestamp with a time zone"
        else:
            if timestamp.utcoffset() is not None:
                return timestamp
            prompt = "Include a time zone, such as +00:00"
        hint = "Enter for now"


def ask_affected_material() -> tuple[UUID | None, str | None]:
    """Check the lot UUID before asking for a serial number.
    Require a serial number when the user skips the lot.
    """
    prompt = "Lot UUID"
    while True:
        lot_text = ask_optional(prompt, "Enter to use a serial number")
        if lot_text is None:
            return None, ask("Serial number")

        try:
            lot_id = UUID(lot_text)
        except ValueError:
            prompt = "Invalid lot UUID. Enter a valid UUID"
            continue

        return lot_id, ask_optional("Serial number")

def ask_record_id(label: str) -> str | None:
    """Find the NCR or CAPA before asking for the rest of the form.
    An empty collection or a Back choice returns the user to the menu.
    """
    try:
        state = ApplicationState.load()
    except DomainError as error:
        print(f"\nError: {error}")
        return None

    ids = [ncr.ncr_id for ncr in state.ncrs] if label == "NCR" else [capa.capa_id for capa in state.capas]
    if not ids:
        print(f"No {label} records found.")
        return None

    prompt = f"{label} ID (full UUID or first {MIN_ID_LENGTH}+ characters, 0 to go back)"
    while True:
        value = input(f"{prompt}: ").strip()
        if value == "0":
            return None
        try:
            return str(find_id(value, ids, label))
        except DomainError as error:
            prompt = f"{error} Enter another ID or 0 to go back"

# NCR MENU
def ncr_menu() -> None:
    """Show options to create, list, view, or close NCRs.
    Intake asks for a lot ID or serial number, and closure asks for the actor role and note.
    """
    while True:
        choice = choose_option(
            "NCR management",
            ["Create NCR", "List NCRs", "View NCR details", "Close NCR"],
            "Back",
        )
        if choice == 0:
            return

        if choice == 1:
            source = ask_choice(
                "Source",
                [value.value for value in Source],
            )

            item_id = ask("Item ID")
            lot_id, serial_no = ask_affected_material()

            quantity = ask_quantity()
            description = ask("Description")

            severity = ask_choice(
                "Severity",
                [value.value for value in Severity],
            )

            detected_by = ask("Detected by (person's name)")

            run_operation(
                handle_ncr_create,
                source=source,
                item_id=item_id,
                lot_id=lot_id,
                serial_no=serial_no,
                quantity=quantity,
                description=description,
                severity=severity,
                detected_by=detected_by,
            )

        elif choice == 2:
            run_operation(handle_ncr_list)

        elif choice == 3:
            ncr_id = ask_record_id("NCR")
            if ncr_id is None:
                continue
            run_operation(handle_ncr_show, ncr_id=ncr_id)

        elif choice == 4:
            ncr_id = ask_record_id("NCR")
            if ncr_id is None:
                continue
            actor = ask("Actor (person performing the closure)")

            actor_role = ask_choice(
                "Actor role",
                [value.value for value in Role],
            )

            closing_note = ask("Closing note")

            run_operation(
                handle_lifecycle_close,
                ncr_id=ncr_id,
                actor=actor,
                actor_role=actor_role,
                closing_note=closing_note,
            )

# CONTAINMENT MENU
def containment_menu() -> None:
    """Show options to record containment, check reminders, or view critical alerts.
    A completed action asks who recorded the completion.
    """
    while True:
        choice = choose_option(
            "Containment management",
            ["Add containment", "List containment records", "Generate containment reminder",
             "View critical containment alerts"],
            "Back",
        )
        if choice == 0:
            return

        if choice == 1:
            ncr_id = ask_record_id("NCR")
            if ncr_id is None:
                continue
            action = ask("Containment action")
            owner = ask("Owner (person responsible)")

            completed = ask_yes_no("Is containment completed?")
            lot_hold = ask_yes_no(
                "Is the affected material on hold?"
            )

            actor = None

            if completed:
                actor = ask(
                    "Actor (person recording containment completion)"
                )

            run_operation(
                handle_containment_add,
                ncr_id=ncr_id,
                action=action,
                owner=owner,
                done_now=completed,
                lot_hold=lot_hold,
                actor=actor,
            )

        elif choice == 2:
            run_operation(handle_containment_list)

        elif choice == 3:
            ncr_id = ask_record_id("NCR")
            if ncr_id is None:
                continue
            run_operation(
                handle_containment_reminder,
                ncr_id=ncr_id,
            )
        elif choice == 4:
            run_operation(handle_quality_alerts)

# INVESTIGATION AND RCA MENU
def rca_menu() -> None:
    """Show options to start an investigation or record an approved RCA.
    The RCA form collects the method, causes, category, and approver details.
    """
    while True:
        choice = choose_option(
            "Investigation and RCA",
            ["Start investigation", "Add and approve RCA"],
            "Back",
        )
        if choice == 0:
            return

        if choice == 1:
            ncr_id = ask_record_id("NCR")
            if ncr_id is None:
                continue
            actor = ask(
                "Actor (person starting the investigation)"
            )

            run_operation(
                handle_investigation_start,
                ncr_id=ncr_id,
                actor=actor,
            )

        elif choice == 2:
            ncr_id = ask_record_id("NCR")
            if ncr_id is None:
                continue

            method = ask_choice(
                "RCA method",
                [value.value for value in Method],
            )

            problem_statement = ask("Problem statement")

            minimum = FIVE_WHY_MIN_CAUSES if method == Method.FIVE_WHY.value else 1
            prompt = f"Number of causes (at least {minimum})"
            while True:
                try:
                    count = int(input(f"{prompt}: ").strip())
                except ValueError:
                    prompt = "Enter the number of causes as a whole number"
                    continue
                if count >= minimum:
                    break
                prompt = f"Enter at least {minimum} {'cause' if minimum == 1 else 'causes'}"

            cause_chain = [
                ask(f"Cause {index}")
                for index in range(1, count + 1)
            ]

            category = ask_choice(
                "Root cause category",
                [value.value for value in RootCauseCategory],
            )

            approved_by = ask("Approved by (person's name)")

            approver_role = ask_choice(
                "Approver role",
                [value.value for value in Role],
            )

            run_operation(
                handle_investigation_add_rca,
                ncr_id=ncr_id,
                method=method,
                problem_statement=problem_statement,
                cause_chain=cause_chain,
                category=category,
                approved_by=approved_by,
                approver_role=approver_role,
            )


# CAPA MENU
def capa_menu() -> None:
    """Show options to create, list, implement, or check escalation for CAPAs.
    The implementation form can use the current time or accept a supplied timestamp.
    """
    while True:
        choice = choose_option(
            "CAPA management",
            ["Create CAPA", "List CAPAs", "Mark CAPA as implemented", "Check CAPA escalation"],
            "Back",
        )
        if choice == 0:
            return

        if choice == 1:
            ncr_id = ask_record_id("NCR")
            if ncr_id is None:
                continue
            capa_type = ask_choice(
                "CAPA type",
                [value.value for value in CapaType],
            )
            action = ask("Action")
            owner = ask("Owner (person responsible)")
            due_date = ask_date("Due date")
            actor = ask("Actor (person creating the CAPA)")
            run_operation(
                handle_capa_create,
                ncr_id=ncr_id,
                capa_type=capa_type,
                action=action,
                owner=owner,
                due_date=due_date,
                actor=actor,
            )
        elif choice == 2:
            run_operation(handle_capa_list)
        elif choice == 3:
            capa_id = ask_record_id("CAPA")
            if capa_id is None:
                continue
            actor = ask("Actor (person marking implementation)")
            run_operation(
                handle_capa_implement,
                capa_id=capa_id,
                actor=actor,
                implemented_at=ask_implementation_time(),
            )
        elif choice == 4:
            capa_id = ask_record_id("CAPA")
            if capa_id is None:
                continue
            run_operation(handle_capa_escalate, capa_id=capa_id)

# EFFECTIVENESS MENU
def effectiveness_menu() -> None:
    """Ask for the CAPA, check result, evidence, and the person recording it.
    Pass those inputs to the verification operation.
    """
    while True:
        choice = choose_option("CAPA effectiveness", ["Record effectiveness result"], "Back")
        if choice == 0:
            return

        capa_id = ask_record_id("CAPA")
        if capa_id is None:
            continue
        result = ask_choice(
            "Effectiveness result",
            [value.value for value in EffectivenessResult],
        )
        evidence = ask("Evidence reference")
        actor = ask("Actor (person performing verification)")
        run_operation(
            handle_effectiveness_verify,
            capa_id=capa_id,
            result=result,
            evidence=evidence,
            actor=actor,
        )

def reports_menu() -> None:
    """Open the selected report, reminders, or critical alerts.
    Choosing Back returns to the main menu.
    """
    reports = [
        ("Overdue containment report", handle_overdue_containment),
        ("Repeat NCR report", handle_repeat_report),
        ("View reminders", handle_reminders),
        ("Quality Manager containment alerts", handle_quality_alerts),
    ]
    while True:
        choice = choose_option("Reports and reminders", [label for label, _ in reports], "Back")
        if choice == 0:
            return
        _, handler = reports[choice - 1]
        run_operation(handler)

def audit_menu() -> None:
    """Show audit history for all records or for just one record type.
    Choosing Back returns to the main menu.
    """
    labels = ["View all audit entries", "View NCR audit entries", "View CAPA audit entries"]
    filters = [None, Entity.NCR.value, Entity.CAPA.value]
    while True:
        choice = choose_option("Audit log", labels, "Back")
        if choice == 0:
            return
        run_operation(handle_audit_view, entity=filters[choice - 1])

def main() -> None:
    """Display the main CLI menu and open the section selected by the user.
    Choosing Exit ends the menu loop.
    """
    sections = [
        ("NCR Management", ncr_menu),
        ("Containment Management", containment_menu),
        ("Investigation and RCA", rca_menu),
        ("CAPA Management", capa_menu),
        ("CAPA Effectiveness", effectiveness_menu),
        ("Reports and Reminders", reports_menu),
        ("Audit Log", audit_menu),
    ]
    while True:
        choice = choose_option("NCR and CAPA Management System", [label for label, _ in sections], "Exit")
        if choice == 0:
            print("\nExiting NCR and CAPA Management System.")
            return
        _, menu = sections[choice - 1]
        menu()

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting NCR and CAPA Management System.")
