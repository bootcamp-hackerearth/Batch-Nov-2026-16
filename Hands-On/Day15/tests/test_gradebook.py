
import pytest
import logging
import requests
from unittest.mock import Mock, patch

from gradebook.models import TraineeRecord
from gradebook.parsing import parse_line, load_file
from gradebook.errors import RecordFormatError
from gradebook.storage import save, load
from gradebook.services import fetch
from gradebook.reports import list_records, summarise







# 1. Test valid parsing
def test_parse_valid_line():
    trainee = parse_line("Rahul,95")

    assert trainee.name == "Rahul"
    assert trainee.score == 95
    assert trainee.grade == "A"


# 2. Test malformed inputs
@pytest.mark.parametrize(
    "raw",
    [
        "Rahul",
        "Rahul,abc",
        "Rahul,95,extra",
        ",85",
        "Rohit,150",
    ]
)
def test_parse_invalid_line(raw):
    with pytest.raises(RecordFormatError):
        parse_line(raw)


# 3. Test grading boundaries
@pytest.mark.parametrize(
    "score, expected_grade",
    [
        (90, "A"),
        (89, "B"),
        (80, "B"),
        (79, "C"),
        (70, "C"),
        (69, "D"),
        (60, "D"),
        (59, "F"),
        (0, "F"),
        (100, "A"),
    ]
)
def test_grading_boundaries(score, expected_grade):
    trainee = TraineeRecord(name="Rahul", score=score)

    assert trainee.grade == expected_grade


# 4. Test invalid score
def test_score_out_of_range():
    from gradebook.errors import ScoreRangeError

    with pytest.raises(ScoreRangeError):
        TraineeRecord(name="Rahul", score=150)


# 5. Test save and load round-trip
def test_save_load_round_trip(tmp_path):
    records = [
        TraineeRecord(name="Rahul", score=95),
        TraineeRecord(name="Priya", score=85),
    ]

    file_path = tmp_path / "trainees.json"

    save(records, file_path)
    loaded_records = load(file_path)

    assert len(loaded_records) == 2
    assert loaded_records[0].name == "Rahul"
    assert loaded_records[0].score == 95
    assert loaded_records[0].grade == "A"
    assert loaded_records[1].name == "Priya"


# 6. Test API success with requests mocked
@patch("gradebook.services.requests.get")
def test_fetch_success(mock_get):
    mock_response = Mock()
    mock_response.json.return_value = {
        "id": 1,
        "name": "Leanne Graham"
    }

    mock_get.return_value = mock_response

    result = fetch(1)

    assert result["id"] == 1
    assert result["name"] == "Leanne Graham"
    mock_get.assert_called_once()


# 7. Test API timeout
@patch("gradebook.services.requests.get")
def test_fetch_timeout(mock_get, caplog):
    from requests.exceptions import Timeout

    mock_get.side_effect = Timeout("Request timed out")

    with caplog.at_level(logging.WARNING):
        result = fetch(1)

    assert result is None
    assert "timed out" in caplog.text


# 8. Test API connection error
@patch("gradebook.services.requests.get")
def test_fetch_connection_error(mock_get, caplog):
    from requests.exceptions import ConnectionError

    mock_get.side_effect = ConnectionError("Connection failed")

    with caplog.at_level(logging.WARNING):
        result = fetch(1)

    assert result is None
    assert "Connection error" in caplog.text


# 9. Test that malformed file records are skipped and logged
def test_load_file_skips_invalid_records(tmp_path, caplog):
    file_path = tmp_path / "trainees.txt"

    file_path.write_text(
        "Rahul,95\n"
        "InvalidRecord\n"
        "Priya,85\n",
        encoding="utf-8"
    )

    with caplog.at_level(logging.WARNING):
        records = load_file(file_path)

    assert len(records) == 2
    assert records[0].name == "Rahul"
    assert records[1].name == "Priya"
    assert "Skipping line" in caplog.text
    
def test_load_file_skips_blank_lines(tmp_path):
    file_path = tmp_path / "trainees.txt"

    file_path.write_text(
        "Rahul,95\n\nPriya,85\n",
        encoding="utf-8"
    )

    records = load_file(file_path)

    assert len(records) == 2
    assert records[0].name == "Rahul"
    assert records[1].name == "Priya"


def test_summarise_empty_records():
    result = summarise([])

    assert result["count"] == 0
    assert result["mean"] == 0
    assert result["min"] is None
    assert result["max"] is None
    assert result["grades"] == {}



# Test HTTP error
@patch("gradebook.services.requests.get")
def test_fetch_http_error(mock_get):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "404 Not Found"
    )
    mock_get.return_value = mock_response

    result = fetch(1)

    assert result is None


# Test general request exception
@patch("gradebook.services.requests.get")
def test_fetch_request_exception(mock_get):
    mock_get.side_effect = requests.exceptions.RequestException(
        "Request failed"
    )

    result = fetch(1)

    assert result is None


# Test invalid JSON response
@patch("gradebook.services.requests.get")
def test_fetch_invalid_json(mock_get):
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.side_effect = ValueError("Invalid JSON")

    mock_get.return_value = mock_response

    result = fetch(1)

    assert result is None

