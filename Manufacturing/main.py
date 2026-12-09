
from datetime import datetime, timezone

from ncr.intake.ncr import create_ncr, AUTOMATIC_HOLDS
from ncr.notifications import NOTIFICATIONS

from ncr.containment import (
    create_containment,
    get_containment_deadline,
    is_containment_overdue,
)

from ncr.rca import create_rca


# In-memory application records
NCR_RECORDS = []
CONTAINMENT_RECORDS = []
RCA_RECORDS = []


def select_ncr():
    """Display NCR records and return the selected NCR."""

    if not NCR_RECORDS:
        print("Create an NCR first.")
        return None

    print("\nAvailable NCR Records:")

    for index, ncr in enumerate(NCR_RECORDS, start=1):
        print(
            f"{index}. Item: {ncr.item_id} | "
            f"Severity: {ncr.severity} | "
            f"NCR ID: {ncr.ncr_id}"
        )

    selected = int(input("\nSelect NCR number: "))

    if selected < 1 or selected > len(NCR_RECORDS):
        print("Invalid NCR selection.")
        return None

    return NCR_RECORDS[selected - 1]


def create_new_ncr():
    print("\n--- CREATE NEW NCR ---")

    source = input("Enter Source: ").lower()
    item_id = input("Enter Item ID: ")
    lot_id = input("Enter Lot ID: ")
    quantity = int(input("Enter Quantity: "))
    severity = input("Enter Severity: ").lower()
    description = input("Enter Description: ")
    detected_by = input("Enter Detected By: ")

    ncr = create_ncr(
        source=source,
        item_id=item_id,
        lot_id=lot_id,
        quantity=quantity,
        severity=severity,
        description=description,
        detected_by=detected_by,
    )

    NCR_RECORDS.append(ncr)

    print("\nNCR created successfully!")
    print("NCR ID:", ncr.ncr_id)
    print("Item ID:", ncr.item_id)
    print("Lot ID:", ncr.lot_id)
    print("Severity:", ncr.severity)
    print("Status:", ncr.status)


def view_ncr_details():
    print("\n--- NCR DETAILS ---")

    if not NCR_RECORDS:
        print("No NCR records found.")
        return

    for ncr in NCR_RECORDS:
        print("\nNCR ID:", ncr.ncr_id)
        print("Item ID:", ncr.item_id)
        print("Lot ID:", ncr.lot_id)
        print("Quantity:", ncr.quantity)
        print("Severity:", ncr.severity)
        print("Description:", ncr.description)
        print("Detected By:", ncr.detected_by)
        print("Status:", ncr.status)


def view_notifications():
    print("\n--- NOTIFICATIONS ---")

    if not NOTIFICATIONS:
        print("No notifications found.")
        return

    for notification in NOTIFICATIONS:
        print("Recipient:", notification.recipient)
        print("Message:", notification.message)


def view_automatic_holds():
    print("\n--- AUTOMATIC LOT HOLDS ---")

    if not AUTOMATIC_HOLDS:
        print("No automatic lot holds found.")
        return

    for hold in AUTOMATIC_HOLDS:
        print("NCR ID:", hold.ncr_id)
        print("Lot Hold:", hold.lot_hold)
        print("Action:", hold.action)
        print("Owner:", hold.owner)


def create_new_containment():
    print("\n--- CREATE CONTAINMENT ---")

    ncr = select_ncr()

    if ncr is None:
        return

    action = input("Enter Containment Action: ")
    owner = input("Enter Responsible Owner: ")

    completed = input(
        "Is containment completed? (yes/no): "
    ).lower()

    done_at = (
        datetime.now(timezone.utc)
        if completed == "yes"
        else None
    )

    containment = create_containment(
        ncr=ncr,
        action=action,
        owner=owner,
        done_at=done_at,
    )

    CONTAINMENT_RECORDS.append(containment)

    deadline = get_containment_deadline(ncr)

    overdue = is_containment_overdue(
        ncr,
        containment,
    )

    print("\nContainment created successfully!")
    print("NCR ID:", containment.ncr_id)
    print("Action:", containment.action)
    print("Owner:", containment.owner)
    print("Lot Hold:", containment.lot_hold)
    print("Completed:", done_at is not None)
    print("Deadline:", deadline)
    print("Overdue:", overdue)


def view_containment_records():
    print("\n--- CONTAINMENT RECORDS ---")

    if not CONTAINMENT_RECORDS:
        print("No containment records found.")
        return

    for containment in CONTAINMENT_RECORDS:
        print("\nNCR ID:", containment.ncr_id)
        print("Action:", containment.action)
        print("Owner:", containment.owner)
        print("Lot Hold:", containment.lot_hold)
        print("Completed:", containment.done_at is not None)


def perform_rca():
    print("\n--- ROOT CAUSE ANALYSIS ---")

    ncr = select_ncr()

    if ncr is None:
        return

    method = input(
        "Enter RCA Method (5why/fishbone): "
    ).lower()

    problem_statement = input(
        "Enter Problem Statement: "
    )

    number_of_causes = int(
        input("Enter number of cause-chain entries: ")
    )

    if number_of_causes <= 0:
        print("Enter at least one cause-chain entry.")
        return

    cause_chain = []

    for i in range(number_of_causes):
        cause = input(f"Enter Cause {i + 1}: ")
        cause_chain.append(cause)

    print("\nRoot Cause Categories:")
    print("man, machine, material, method, measurement, environment")

    root_cause_category = input(
        "Enter Root Cause Category: "
    ).lower()

    approved_by = input(
        "Enter Quality Engineer Name: "
    )

    approver_role = input(
        "Enter Approver Role (quality_engineer): "
    ).lower()

    rca = create_rca(
        ncr=ncr,
        method=method,
        problem_statement=problem_statement,
        cause_chain=cause_chain,
        root_cause_category=root_cause_category,
        approved_by=approved_by,
        approver_role=approver_role,
    )

    RCA_RECORDS.append(rca)

    print("\nRCA created and approved successfully!")
    print("NCR ID:", rca.ncr_id)
    print("Method:", rca.method)
    print("Problem:", rca.problem_statement)
    print("Root Cause Category:", rca.root_cause_category)
    print("Approved By:", rca.approved_by)
    print("Number of Causes:", len(rca.cause_chain))


def view_rca_records():
    print("\n--- RCA RECORDS ---")

    if not RCA_RECORDS:
        print("No RCA records found.")
        return

    for rca in RCA_RECORDS:
        print("\nNCR ID:", rca.ncr_id)
        print("Method:", rca.method)
        print("Problem:", rca.problem_statement)
        print("Root Cause Category:", rca.root_cause_category)
        print("Cause Chain:", rca.cause_chain)
        print("Approved By:", rca.approved_by)


def main():

    while True:
        print("\n========================================")
        print("  MANUFACTURING NCR MANAGEMENT SYSTEM")
        print("========================================")

        print("\n1. Create New NCR")
        print("2. View NCR Details")
        print("3. View Notifications")
        print("4. View Automatic Lot Holds")
        print("5. Create Containment")
        print("6. View Containment Records")
        print("7. Perform Root Cause Analysis")
        print("8. View RCA Records")
        print("9. Exit")

        choice = input("\nEnter your choice: ")

        try:
            if choice == "1":
                create_new_ncr()

            elif choice == "2":
                view_ncr_details()

            elif choice == "3":
                view_notifications()

            elif choice == "4":
                view_automatic_holds()

            elif choice == "5":
                create_new_containment()

            elif choice == "6":
                view_containment_records()

            elif choice == "7":
                perform_rca()

            elif choice == "8":
                view_rca_records()

            elif choice == "9":
                print("\nApplication closed successfully.")
                break

            else:
                print("\nInvalid choice. Please try again.")

        except ValueError as error:
            print("\nError:", error)


if __name__ == "__main__":
    main()
