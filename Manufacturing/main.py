
from ncr.intake import create_ncr, AUTOMATIC_HOLDS
from ncr.notifications import NOTIFICATIONS


# Stores NCR records during application execution.
NCR_RECORDS = []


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


def main():

    while True:
        print("\n========================================")
        print("  MANUFACTURING NCR MANAGEMENT SYSTEM")
        print("========================================")

        print("\n1. Create New NCR")
        print("2. View NCR Details")
        print("3. View Notifications")
        print("4. View Automatic Lot Holds")
        print("5. Exit")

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
                print("\nApplication closed successfully.")
                break

            else:
                print("\nInvalid choice. Please try again.")

        except ValueError as error:
            print("\nError:", error)


if __name__ == "__main__":
    main()
