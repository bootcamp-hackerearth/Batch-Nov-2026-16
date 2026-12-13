from datetime import datetime, timedelta
from unittest.mock import patch
from uuid import uuid4
import pytest
from ncr.app import create_app

@pytest.fixture
def containment_data():
    return {"action": "Isolate batch", "owner": "qa-1", "lot_hold": False}

@pytest.mark.parametrize("severity, hours, late", [
    ("critical", 24, False),
    ("critical", 24, True),
    ("major", 72, False),
    ("major", 72, True),
    ("minor", 72, False),
    ("minor", 72, True),
])
def test_containment_deadline(containment_data, severity, hours, late):
    ncr_id = uuid4()
    detected_at = datetime(2026, 1, 1)
    done_at = detected_at + timedelta(hours=hours)
    if late:
        done_at += timedelta(microseconds=1)

    client = create_app("mysql://localhost/test").test_client()
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = {
            "ncr_id": ncr_id.hex, "status": "open", "severity": severity,
            "detected_at": detected_at, "recorded_at": done_at,
        }
        response = client.post(f"/api/v1/ncrs/{ncr_id}/containment", json=containment_data)

    if late:
        assert response.status_code == 422
        assert response.json == {"status": "contained", "late": True}
    else:
        assert response.status_code == 200
        assert response.json == {"status": "contained"}

    _, log, update, insert = cursor.execute.call_args_list
    assert insert.args[1] == (ncr_id.hex, "Isolate batch", "qa-1", done_at, severity == "critical")
    assert update.args[1] == ("contained", ncr_id.hex)
    assert log.args[1] == (ncr_id.hex, "open", "contained", "ncr-service", done_at)
    connection.commit.assert_called_once()

@pytest.mark.parametrize("field, value", [("action", " "), ("owner", None), ("lot_hold", 1)])
def test_invalid_containment(containment_data, field, value):
    containment_data[field] = value
    client = create_app().test_client()
    with patch("mysql.connector.connect") as connect:
        response = client.post(f"/api/v1/ncrs/{uuid4()}/containment", json=containment_data)

    assert response.status_code == 422
    assert field in response.json["error"]
    connect.assert_not_called()

@pytest.mark.parametrize("ncr, code", [(None, 404), ({"status": "contained"}, 409)])
def test_containment_blocked(containment_data, ncr, code):
    client = create_app("mysql://localhost/test").test_client()
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = ncr
        response = client.post(f"/api/v1/ncrs/{uuid4()}/containment", json=containment_data)

    assert response.status_code == code
    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()
