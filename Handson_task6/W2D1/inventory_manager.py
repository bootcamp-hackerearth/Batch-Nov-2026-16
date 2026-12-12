
# Inventory Manager using Dictionary

inventory = {}

def add_item():
    item_id = input("Enter item ID: ")
    name = input("Enter item name: ")
    quantity = int(input("Enter quantity: "))
    price = float(input("Enter price: "))

    inventory[item_id] = {
        "name": name,
        "quantity": quantity,
        "price": price
    }

    print("Item added successfully!")


def search_item():
    item_id = input("Enter item ID to search: ")

    if item_id in inventory:
        print("Item found:", inventory[item_id])
    else:
        print("Item not found!")


def update_item():
    item_id = input("Enter item ID to update: ")

    if item_id in inventory:
        quantity = int(input("Enter new quantity: "))
        inventory[item_id]["quantity"] = quantity
        print("Item updated successfully!")
    else:
        print("Item not found!")


def delete_item():
    item_id = input("Enter item ID to delete: ")

    if item_id in inventory:
        del inventory[item_id]
        print("Item deleted successfully!")
    else:
        print("Item not found!")


def display_items():
    if not inventory:
        print("Inventory is empty!")
    else:
        print("\n--- Inventory Details ---")
        for item_id, details in inventory.items():
            print("ID:", item_id)
            print("Name:", details["name"])
            print("Quantity:", details["quantity"])
            print("Price:", details["price"])
            print("----------------------")


while True:
    print("\n===== INVENTORY MANAGER =====")
    print("1. Add Item")
    print("2. Search Item")
    print("3. Update Item")
    print("4. Delete Item")
    print("5. Display All Items")
    print("6. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_item()
    elif choice == "2":
        search_item()
    elif choice == "3":
        update_item()
    elif choice == "4":
        delete_item()
    elif choice == "5":
        display_items()
    elif choice == "6":
        print("Exiting Inventory Manager...")
        break
    else:
        print("Invalid choice!")
