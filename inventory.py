inventory = [
    {"id": 1, "name": "Laptop", "quantity": 10, "price": 45000},
    {"id": 2, "name": "Mouse", "quantity": 25, "price": 500},
    {"id": 3, "name": "Keyboard", "quantity": 15, "price": 1200}
]


#inventory = []


# 1. Adding an item
def add_item():
    item_id = int(input("Enter item ID: "))
    name = input("Enter item name: ")
    quantity = int(input("Enter quantity: "))
    price = float(input("Enter price: "))

    # Check whether ID already exists
    for item in inventory:
        if item["id"] == item_id:
            print("Item ID already exists!")
            return

    item = {
        "id": item_id,
        "name": name,
        "quantity": quantity,
        "price": price
    }

    inventory.append(item)
    print("Item added successfully!")


# 2 Searching for an item
def search_item():
    search_id = int(input("Enter item ID to search: "))

    for item in inventory:
        if item["id"] == search_id:
            print("Item found:", item)
            return

    print("Item not found!")


# 3 Updating an item
def update_item():
    update_id = int(input("Enter item ID to update: "))

    for item in inventory:
        if item["id"] == update_id:
            print("1. Update name")
            print("2. Update quantity")
            print("3. Update price")

            choice = input("Enter your choice: ")

            if choice == "1":
                item["name"] = input("Enter new name: ")

            elif choice == "2":
                item["quantity"] = int(input("Enter new quantity: "))

            elif choice == "3":
                item["price"] = float(input("Enter new price: "))

            else:
                print("Invalid choice!")
                return

            print("Item updated successfully!")
            return

    print("Item not found!")


# 4 Deleting an item
def delete_item():
    delete_id = int(input("Enter item ID to delete: "))

    for item in inventory:
        if item["id"] == delete_id:
            inventory.remove(item)
            print("Item deleted successfully!")
            return

    print("Item not found!")


# 5 Display
def display_inventory():
    if not inventory:
        print("Inventory is empty!")
        return

    for item in inventory:
        print(item)


while True:
    print("\n===== INVENTORY MANAGER =====")
    print("1. Add Item")
    print("2. Search Item")
    print("3. Update Item")
    print("4. Delete Item")
    print("5. Display Inventory")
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
        display_inventory()

    elif choice == "6":
        print("Exiting Inventory Manager...")
        break

    else:
        print("Invalid choice! Try again.")
