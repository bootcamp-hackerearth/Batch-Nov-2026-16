from models import ProductDefect, ProcessDefect, DefectManager, SEVERITY_LEVELS, STATUSES
from storage import load_defects, save_defects
from api_client import get_inspectors, get_inspector_name
from exceptions import DefectTrackerError


def add_defect(manager):
    defect_type =input("Type (product/process): ").strip().lower()
    if defect_type not in ("product", "process"):
        raise ValueError("Type must be product or process")
    title =input("Title: ").strip()
    print("Severity options:", ", ".join(SEVERITY_LEVELS))
    severity =input("Severity: ").strip().title()
    category =input("Category: ").strip().title()
    defect_class =ProductDefect if defect_type == "product" else ProcessDefect
    defect =defect_class(manager.next_id(), title, severity, category)
    manager.add(defect)
    print("Added:",defect) 
        
def list_defects(manager):
    if len(manager) ==0:
        print("No defects yet.")
    for defect in manager:
        print(defect)

def update_status(manager):
    defect_id =int(input("Defect ID: "))
    print("Status options:", ", ".join(STATUSES))
    status =input("New status: ").strip().title()
    manager.update_status(defect_id,status)
    print("Status updated.")

def delete_defect(manager):
    defect_id =int(input("Defect ID: "))
    manager.delete(defect_id)
    print("Deleted.")

def show_open_defects(manager):
    count =0
    for defect in manager.open_defects():
        print(defect)
        count +=1
    print(f"{count} open defect(s)")

def show_summary(manager):
    for status, defects in manager.group_by_status().items():
        print(f"{status}: {len(defects)}")

def show_inspectors(manager):
    for inspector_id, name in get_inspectors().items():
        print(f"{inspector_id}: {name}")

def assign_inspector(manager):
    defect_id =int(input("Defect ID: "))
    manager.find(defect_id)
    inspector_id =int(input("Inspector ID (1-10): "))
    name =get_inspector_name(inspector_id)
    manager.assign_inspector(defect_id, name)
    print(f"Assigned to {name}")


def show_menu():
    print("\n=== Defect Tracker ===")
    print("1. Add defect")
    print("2. List all defects")
    print("3. Update defect status")
    print("4. Delete defect")
    print("5. Show open defects")
    print("6. Show summary")
    print("7. Show inspectors (API)")
    print("8. Assign inspector (API)")
    print("0. Exit")

ACTIONS = {
    "1":add_defect,
    "2":list_defects,
    "3":update_status,
    "4":delete_defect,
    "5":show_open_defects,
    "6":show_summary,
    "7":show_inspectors,
    "8":assign_inspector,
}

def main():
    try:
        manager =load_defects()
    except DefectTrackerError as error:
        print("Warning:", error)
        manager =DefectManager()
    while True:
        show_menu()
        choice =input("Choose an option: ").strip()
        if choice =="0":
            print("Goodbye!")
            break
        action =ACTIONS.get(choice)
        if action is None:
            print("Invalid option, try again.")
            continue
        try:
            action(manager)
            save_defects(manager)
        except DefectTrackerError as error:
            print("Error:", error)
        except ValueError as error:
            print("Invalid input:", error)


if __name__ == "__main__":
    main()