
from pathlib import Path
import logging

from gradebook.models import TraineeRecord
from gradebook.errors import RecordFormatError, GradebookError


logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


def parse_line(raw: str) -> TraineeRecord:
    try:
        name_part, score_part = raw.strip().split(",")

        name = name_part.strip()
        score = float(score_part.strip())

        return TraineeRecord(name=name, score=score)

    except ValueError as e:
        raise RecordFormatError(
            f"Invalid record format: {raw}"
        ) from e

    except GradebookError as e:
        raise RecordFormatError(
            f"Invalid trainee record: {raw}"
        ) from e


def load_file(path: str | Path) -> list[TraineeRecord]:
    records = []
    file_path = Path(path)

    with file_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                record = parse_line(line)
                records.append(record)

            except RecordFormatError as e:
                logger.warning(
                    "Skipping line %s: %s",
                    line_number,
                    e
                )

    return records
