import json
import os
from models import ProductDefect, ProcessDefect, DefectManager
from exceptions import StorageError
DEFECT_CLASSES = {"Product": ProductDefect, "Process": ProcessDefect}
def save_defects(manager, filename="data.json"):
    data = [defect.to_dict() for defect in manager]
    try:
        with open(filename, "w") as file:
            json.dump(data, file, indent=4)
    except OSError as error:
        raise StorageError(f"Could not save data: {error}")
    
def load_defects(filename="data.json"):
    if not os.path.exists(filename):
        return DefectManager()
    try:
        with open(filename) as file:
            data = json.load(file)
        defects = []
        for item in data:
            defect_class = DEFECT_CLASSES[item.pop("type")]
            defects.append(defect_class(**item))
    except (json.JSONDecodeError, KeyError, TypeError):
        raise StorageError("Data file is damaged or in the wrong format")
    return DefectManager(defects)