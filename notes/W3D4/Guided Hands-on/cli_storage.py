import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)

FILE_PATH = Path("data.json")

def load_data() -> list[dict[str, str]]:
    try:
        with FILE_PATH.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("JSON data must be a list.")

        if not all(
            isinstance(item, dict)
            and all(
                isinstance(key, str) and isinstance(value, str)
                for key, value in item.items()
            )
            for item in data
        ):
            raise ValueError("Invalid data format.")

        return data

    except FileNotFoundError:
        logging.info("Data file not found. Starting with empty data.")
        return []

    except json.JSONDecodeError:
        logging.error("Invalid JSON file.")
        return []

def save_data(data: list[dict[str, str]]) -> None:
    with FILE_PATH.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

def add_record(data: list[dict[str, str]]) -> list[dict[str, str]]:
    name = input("Enter name: ")
    role = input("Enter role: ")

    record = {
        "name": name,
        "role": role
    }

    data.append(record)
    return data

def display_data(data: list[dict[str, str]]) -> None:
    if not data:
        print("No records found.")
        return

    for record in data:
        print(f"Name: {record['name']}, Role: {record['role']}")

def main() -> None:
    data = load_data()

    while True:
        print("\n1. Add record")
        print("2. Display records")
        print("3. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            data = add_record(data)
            save_data(data)
            print("Record saved successfully.")

        elif choice == "2":
            display_data(data)

        elif choice == "3":
            print("Exiting application.")
            break

        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()