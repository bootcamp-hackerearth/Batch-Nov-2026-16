import json
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
import pytest
from ncr.app import create_app

@pytest.fixture
def rca_data():
    return {
        "actor_id": "QE001",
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

    client = create_app("ncr_db_test").test_client()
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [{
            "ncr_id": ncr_id.hex, "status": "contained", "recorded_at": recorded_at,
            "item_id": "ITM-1003",
        }, {"user_id": "QE001"}]
        response = client.post(f"/api/v1/ncrs/{ncr_id}/rca", json=rca_data)

    assert response.status_code == 201
    assert response.json == {"status": "investigating"}
    _, _, log, update, insert, _, _ = cursor.execute.call_args_list
    assert insert.args[1] == (
        method, rca_data["problem_statement"],
        json.dumps(rca_data["cause_chain"]), "machine", "QE001", recorded_at, ncr_id.hex,
    )
    assert update.args[1] == ("investigating", ncr_id.hex)
    assert log.args[1] == (ncr_id.hex, "contained", "investigating", "QE001", recorded_at)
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
    client = create_app("ncr_db_test").test_client()
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = {"status": status}
        response = client.post(f"/api/v1/ncrs/{uuid4()}/rca", json=rca_data)

    assert response.status_code == 409
    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()

@pytest.fixture
def approval_db():
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        yield connection, cursor

def test_approve_rca(approval_db):
    ncr_id = uuid4()
    connection, cursor = approval_db
    cursor.fetchone.side_effect = [
        {"status": "investigating", "detected_by": "QE001"},
        {"status": "pending", "approved_at": None},
        {"user_id": "QE002", "role": "quality_engineer"}, None,
    ]
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/ncrs/{ncr_id}/rca/approve", json={"approver_id": "QE002"})

    assert response.status_code == 200
    assert response.json == {"status": "investigating"}
    _, _, _, update, _ = cursor.execute.call_args_list
    assert "UPDATE rca" in update.args[0]
    assert "approved_at = UTC_TIMESTAMP(6)" in update.args[0]
    assert update.args[1] == ("QE002", ncr_id.hex)
    connection.commit.assert_called_once()

@pytest.mark.parametrize("approver, rca, code", [
    ("QE001", {"status": "pending", "approved_at": None}, 403),
    ("QM001", {"status": "pending", "approved_at": None}, 403),
    ("unknown", {"status": "pending", "approved_at": None}, 403),
    ("QE002", None, 409),
    ("QE002", {"status": "approved", "approved_at": datetime(2026, 1, 1)}, 409),
])
def test_approval_blocked(approval_db, approver, rca, code):
    connection, cursor = approval_db
    users = {
        "QE001": {"user_id": "QE001", "role": "quality_engineer"},
        "QE002": {"user_id": "QE002", "role": "quality_engineer"},
        "QM001": {"user_id": "QM001", "role": "quality_manager"},
    }
    cursor.fetchone.side_effect = [
        {"status": "investigating", "detected_by": "QE001"}, rca, users.get(approver),
    ]
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/rca/approve", json={"approver_id": approver})

    assert response.status_code == code
    assert "error" in response.json
    assert cursor.execute.call_count == (2 if rca is None else 3)
    connection.commit.assert_not_called()

def test_approval_missing_ncr(approval_db):
    connection, cursor = approval_db
    cursor.fetchone.return_value = None
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/rca/approve", json={"approver_id": "QE002"})

    assert response.status_code == 404
    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()

@pytest.mark.parametrize("data", [{}, {"approver_id": " "}, {"approver_id": 123}])
def test_invalid_approver(data):
    client = create_app().test_client()
    with patch("mysql.connector.connect") as connect:
        response = client.post(f"/api/v1/ncrs/{uuid4()}/rca/approve", json=data)

    assert response.status_code == 422
    connect.assert_not_called()
