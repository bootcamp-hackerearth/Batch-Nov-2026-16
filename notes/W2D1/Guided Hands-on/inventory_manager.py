inventory = []

while True:
    print("\n--- Inventory Manager ---")
    print("1. Add item")
    print("2. Search item")
    print("3. Update item")
    print("4. Delete item")
    print("5. View inventory")
    print("6. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        item_id = input("Enter item ID: ")

        id_exists = False

        for item in inventory:
            if item["id"] == item_id:
                id_exists = True
                break

        if id_exists:
            print("Item ID already exists.")
            continue

        name = input("Enter item name: ")
        quantity = int(input("Enter quantity: "))
        price = float(input("Enter price: "))

        item = {
            "id": item_id,
            "name": name,
            "quantity": quantity,
            "price": price
        }

        inventory.append(item)
        print("Item added successfully.")

    elif choice == "2":
        item_id = input("Enter item ID to search: ")

        for item in inventory:
            if item["id"] == item_id:
                print(item)
                break
        else:
            print("Item not found.")

    elif choice == "3":
        item_id = input("Enter item ID to update: ")

        for item in inventory:
            if item["id"] == item_id:
                item["name"] = input("Enter new name: ")
                item["quantity"] = int(input("Enter new quantity: "))
                item["price"] = float(input("Enter new price: "))
                print("Item updated successfully.")
                break
        else:
            print("Item not found.")

    elif choice == "4":
        item_id = input("Enter item ID to delete: ")

        for item in inventory:
            if item["id"] == item_id:
                inventory.remove(item)
                print("Item deleted successfully.")
                break
        else:
            print("Item not found.")

    elif choice == "5":
        if not inventory:
            print("Inventory is empty.")
        else:
            for item in inventory:
                print(item)

    elif choice == "6":
        print("Exiting inventory manager.")
        break

    else:
        print("Invalid choice.")