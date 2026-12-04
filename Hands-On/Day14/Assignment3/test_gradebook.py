
import sys
from pathlib import Path
import pytest


# Add Day 13 project location so we can import gradebook
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Day13"))

from gradebook.parsing import parse_line
from gradebook.grading import grade
from gradebook.parsing import RecordFormatError
# Add Assignment 2 location
sys.path.insert(0, r"O:\Day14\Assignment2")

# Import TraineeRecord
from assignment2_dataclasses import TraineeRecord
from assignment2_dataclasses import ScoreRangeError

def test_parse_line_valid():
    # Arrange
    raw = "Alice:92"

    # Act
    result = parse_line(raw)

    # Assert
    assert result == ("Alice", 92)


def test_grade_high_score():
    # Arrange
    score = 95

    # Act
    result = grade(score)

    # Assert
    assert result == "A"

@pytest.fixture
def roster():
    return [
        TraineeRecord("Alice", 95),
        TraineeRecord("Bob", 82),
        TraineeRecord("Charlie", 65)
    ]

@pytest.fixture
def scores_file(tmp_path):
    # Create a temporary scores file
    file_path = tmp_path / "scores.txt"

    # Write sample data
    file_path.write_text(
        "Alice:95\nBob:82\nCharlie:65",
        encoding="utf-8"
    )

    return file_path

def test_roster(roster):
    # Arrange
    expected_count = 3

    # Act
    result = len(roster)

    # Assert
    assert result == expected_count

def test_scores_file(scores_file):
    # Arrange
    expected_content = "Alice:95\nBob:82\nCharlie:65"

    # Act
    result = scores_file.read_text(encoding="utf-8")

    # Assert
    assert result == expected_content    


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Alice:92", ("Alice", 92)),
        (" BOB : 55 ", ("BOB", 55)),
        ("Charlie:0", ("Charlie", 0)),
        ("David:100", ("David", 100)),
        ("Eve:75", ("Eve", 75)),
    ]
)
def test_parse_line_parametrized(raw, expected):
    # Arrange
    # Input and expected values are provided by parametrize

    # Act
    result = parse_line(raw)

    # Assert
    assert result == expected    


@pytest.mark.parametrize(
    "raw",
    [
        "Alice",          # Missing score
        ":90",            # Empty name
        "Bob:abc",        # Non-integer score
        "Charlie:101",    # Score above 100
    ]
)
def test_parse_line_invalid(raw):
    # Arrange
    # Invalid input is provided by parametrize

    # Act & Assert
    with pytest.raises(RecordFormatError):
        parse_line(raw)
def test_score_range_error_payload():
    # Arrange
    invalid_score = 150

    # Act & Assert
    with pytest.raises(ScoreRangeError) as exc:
        TraineeRecord("Alice", invalid_score)

    # Assert
    assert exc.value.value == 150