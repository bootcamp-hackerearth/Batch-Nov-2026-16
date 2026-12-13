import json
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
import pytest
from ncr.app import create_app

@pytest.fixture
def rca_data():
    return {
        "method": "5why",
        "problem_statement": "Two housings cracked on line 2 during the morning shift.",
        "cause_chain": ["Excess pressure", "Stuck valve", "Debris in valve"],
        "root_cause_category": "machine",
    }

@pytest.mark.parametrize("method", ["5why", "fishbone"])
def test_save_rca(rca_data, method):
    ncr_id = uuid4()
    recorded_at = datetime(2026, 1, 2)
    rca_data["method"] = method
    if method == "fishbone":
        rca_data["cause_chain"] = ["Machine: stuck valve"]

    client = create_app("mysql://localhost/test").test_client()
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = {
            "ncr_id": ncr_id.hex, "status": "contained", "recorded_at": recorded_at,
        }
        response = client.post(f"/api/v1/ncrs/{ncr_id}/rca", json=rca_data)

    assert response.status_code == 201
    assert response.json == {"status": "investigating"}
    _, log, update, insert = cursor.execute.call_args_list
    assert insert.args[1] == (
        ncr_id.hex, method, rca_data["problem_statement"],
        json.dumps(rca_data["cause_chain"]), "machine",
    )
    assert update.args[1] == ("investigating", ncr_id.hex)
    assert log.args[1] == (ncr_id.hex, "contained", "investigating", "ncr-service", recorded_at)
    connection.commit.assert_called_once()

@pytest.mark.parametrize("field, value", [
    ("cause_chain", []),
    ("cause_chain", ["One"]),
    ("cause_chain", ["One", "Two"]),
    ("cause_chain", ["One", "Two", " "]),
    ("cause_chain", "not a list"),
    ("method", "other"),
    ("problem_statement", " "),
    ("root_cause_category", "unknown"),
])
def test_invalid_rca(rca_data, field, value):
    rca_data[field] = value
    client = create_app().test_client()
    with patch("mysql.connector.connect") as connect:
        response = client.post(f"/api/v1/ncrs/{uuid4()}/rca", json=rca_data)

    assert response.status_code == 422
    assert field in response.json["error"]
    connect.assert_not_called()

@pytest.mark.parametrize("status", ["open", "verifying"])
def test_rca_blocked(rca_data, status):
    client = create_app("mysql://localhost/test").test_client()
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = {"status": status}
        response = client.post(f"/api/v1/ncrs/{uuid4()}/rca", json=rca_data)

    assert response.status_code == 409
    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()
