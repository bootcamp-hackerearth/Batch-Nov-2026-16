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
    MIN_ID_LENGTH,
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
    run_operation as application_run_operation,
)
from ncr.models import CapaType, EffectivenessResult, Entity, Method, Role, RootCauseCategory, Severity, Source

# INPUT HELPERS
def ask(prompt: str) -> str:
    """Prompt for a required text value.
    Strip surrounding spaces and ask again if the answer is blank.
    """
    while True:
        value = input(f"{prompt}: ").strip()
        if value:
            return value
        print("This field cannot be empty.")

def ask_optional(prompt: str) -> str | None:
    """Prompt for text the user can skip.
    Return None when the user presses Enter without entering a value.
    """
    value = input(f"{prompt} (press Enter to skip): ").strip()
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

    while True:
        value = input("\nSelect an option: ").strip()
        try:
            number = int(value)
        except ValueError:
            number = -1
        if 1 <= number <= len(labels) or (number == 0 and exit_label is not None):
            return number
        print("Invalid option. Select one of the displayed numbers.")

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
    while True:
        try:
            return Decimal(ask("Quantity (positive decimal number)"))
        except InvalidOperation:
            print("Enter a valid decimal number.")

def ask_date(prompt: str) -> date:
    """Ask for a calendar date in the displayed YYYY-MM-DD format.
    Keep asking if the date cannot be read.
    """
    while True:
        try:
            return date.fromisoformat(ask(f"{prompt} (YYYY-MM-DD)"))
        except ValueError:
            print("Enter a date in YYYY-MM-DD format.")

def ask_implementation_time() -> datetime | None:
    """Read the time the CAPA was implemented and pass it to the core for validation.
    An empty answer lets the application use the current time.
    """
    while True:
        value = ask_optional("Implementation time (ISO 8601 with timezone, or Enter for now)")
        if value is None:
            return None
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            print("Enter a valid ISO 8601 timestamp.")


def ask_affected_material() -> tuple[UUID | None, str | None]:
    """Ask for a lot UUID, a serial number, or both.
    If a lot ID is entered, make sure it is a UUID before sending it to the core.
    """
    while True:
        lot_text = ask_optional("Lot UUID")
        serial_no = ask_optional("Serial number")
        try:
            lot_id = UUID(lot_text) if lot_text else None
            return lot_id, serial_no
        except ValueError:
            print("Enter a valid UUID.")

def ask_record_id(label: str) -> str:
    """Ask for an NCR or CAPA ID using the application's minimum prefix length.
    The application checks that the supplied prefix identifies one record.
    """
    return ask(f"{label} ID (full UUID or at least {MIN_ID_LENGTH} characters)")

def pause() -> None:
    """Wait for Enter before showing the menu again.
    This gives the user time to read the result of the previous operation.
    """
    input("\nPress Enter to return to the menu...")

# OPERATION RUNNER
def run_operation(handler, **values: object) -> None:
    """Pass menu inputs to the application function that handles the selected action.
    Pause afterward so the result stays visible.
    """
    application_run_operation(handler, **values)
    pause()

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
            run_operation(handle_ncr_show, ncr_id=ncr_id)

        elif choice == 4:
            ncr_id = ask_record_id("NCR")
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
    """Show the critical alert queue and options to record, list, or check containment.
    A completed action asks who recorded the completion.
    """
    application_run_operation(handle_quality_alerts)
    while True:
        choice = choose_option(
            "Containment management",
            ["Add containment", "List containment records", "Generate containment reminder"],
            "Back",
        )
        if choice == 0:
            return

        if choice == 1:
            ncr_id = ask_record_id("NCR")
            action = ask("Containment action")
            owner = ask("Owner (person responsible)")

            completed = ask_yes_no("Is containment completed?")
            lot_hold = ask_yes_no(
                "Has the affected lot been placed on hold?"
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
            run_operation(
                handle_containment_reminder,
                ncr_id=ncr_id,
            )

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

            method = ask_choice(
                "RCA method",
                [value.value for value in Method],
            )

            problem_statement = ask("Problem statement")

            while True:
                try:
                    count = int(
                        ask("Number of causes (positive whole number)")
                    )

                    if count < 1:
                        print("Enter at least one cause.")
                        continue

                    break

                except ValueError:
                    print("Enter a valid whole number.")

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
            actor = ask("Actor (person marking implementation)")
            run_operation(
                handle_capa_implement,
                capa_id=capa_id,
                actor=actor,
                implemented_at=ask_implementation_time(),
            )
        elif choice == 4:
            capa_id = ask_record_id("CAPA")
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

        if choice == 1:
            capa_id = ask_record_id("CAPA")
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
