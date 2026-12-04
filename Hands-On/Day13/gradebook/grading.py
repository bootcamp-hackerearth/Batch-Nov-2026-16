
from gradebook.parsing import PASS_MARK


def grade(score: int) -> str:
    """Return the letter grade for a score."""

    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= PASS_MARK:
        return "D"
    else:
        return "F"


def passing(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Return records of students who passed."""

    return [
        (name, score)
        for name, score in records
        if score >= PASS_MARK
    ]


if __name__ == "__main__":
    # Demo runs with: python -m gradebook.grading
    # Normal import does not execute this demo.
    demo_records = [("Alice", 92), ("Bob", 55)]
    print(passing(demo_records))
