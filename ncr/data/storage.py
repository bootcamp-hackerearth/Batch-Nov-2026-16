
import json
from pathlib import Path


# JSON file where NCR records will be stored
DATA_FILE = Path(__file__).with_name("ncr_records.json")


def load_records():

    # Check whether the JSON file exists
    if not DATA_FILE.exists():
        return []

    # Read records from JSON
    with open(DATA_FILE, "r") as file:
        records = json.load(file)

    return records


def save_records(records):

    # Save records into JSON
    with open(DATA_FILE, "w") as file:
        json.dump(records, file, indent=4)

    print("Records saved successfully.")
