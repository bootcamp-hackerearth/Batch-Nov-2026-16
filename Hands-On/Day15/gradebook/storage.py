
import json
from pathlib import Path
from gradebook.models import TraineeRecord


def save(records: list[TraineeRecord], path: str | Path) -> None:
    file_path = Path(path)
    data = [record.to_dict() for record in records]

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load(path: str | Path) -> list[TraineeRecord]:
    file_path = Path(path)

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return [TraineeRecord.from_dict(item) for item in data]
