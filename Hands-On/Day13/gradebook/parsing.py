class RecordFormatError(ValueError):
    """Raised when a trainee record has an invalid format."""
    pass




PASS_MARK = 60


def parse_line(raw: str) -> tuple[str, int]:
    """Parse and validate a name:score record."""

    parts = raw.split(":")

    if len(parts) != 2:
        raise RecordFormatError("Invalid format. Expected name:score")

    name = parts[0].strip()
    score_text = parts[1].strip()

    if not name:
        raise RecordFormatError("Name cannot be empty")

    try:
        score = int(score_text)
    except ValueError as exc:
        raise RecordFormatError("Score must be an integer") from exc

    if not 0 <= score <= 100:
        raise RecordFormatError("Score must be between 0 and 100")

    return name, score


if __name__ == "__main__":
    # Demo runs with: python -m gradebook.parsing
    # Normal import does not execute this demo.
    print(parse_line("Demo:75"))
