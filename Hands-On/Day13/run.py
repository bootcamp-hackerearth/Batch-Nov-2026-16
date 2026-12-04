
# from gradebook import parse_line, grade, passing


# def main() -> None:
#     """Run the gradebook demo."""

#     raw_records = ["Alice:92", "Bob:55"]

#     records = [parse_line(raw) for raw in raw_records]

#     results = [
#         f"{name}: {score} ({grade(score)})"
#         for name, score in records
#     ]

#     print(" | ".join(results))


# Form 1: Import the complete module.
# Best when you want to clearly show which module provides the function.
import gradebook.grading

# Form 2: Import specific functions.
# Best when you only need a few functions from a module.
from gradebook.grading import grade, passing

# Form 3: Import using an alias.
# Best when you want a shorter module name or to avoid naming conflicts.
import gradebook.grading as grading

from gradebook import parse_line


def main() -> None:
    """Demonstrate the three import forms."""

    records = [
        parse_line("Alice:92"),
        parse_line("Bob:55")
    ]

    # Form 1 demonstration
    print("Form 1:", gradebook.grading.grade(92))

    # Form 2 demonstration
    print("Form 2:", grade(92))

    # Form 3 demonstration
    print("Form 3:", grading.grade(92))

    print("Passing students:", passing(records))


if __name__ == "__main__":
    main()


