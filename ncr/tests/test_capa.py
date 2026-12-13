from datetime import date, datetime
from unittest.mock import patch
from uuid import UUID, uuid4
import pytest
from ncr.app import create_app

@pytest.fixture
def capa_data():
    return {
        "type": "corrective",
        "action": "Replace the valve",
        "owner": "DO001",
        "due_date": "2026-01-31",
    }

@pytest.fixture
def capa_db():
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        yield connection, cursor

@pytest.mark.parametrize("capa_type, due_date", [
    ("corrective", "2026-01-01"),
    ("corrective", "2026-01-31"),
    ("preventive", "2026-03-02"),
])
def test_add_capa(capa_db, capa_data, capa_type, due_date):
    ncr_id = uuid4()
    recorded_at = datetime(2026, 1, 1, 15)
    connection, cursor = capa_db
    cursor.fetchone.side_effect = [
        {"ncr_id": ncr_id.hex, "status": "investigating", "recorded_at": recorded_at},
        {"approved_at": datetime(2026, 1, 1, 12)},
    ]
    capa_data["type"] = capa_type
    capa_data["due_date"] = due_date
    client = create_app("mysql://localhost/test").test_client()
    response = client.post(f"/api/v1/ncrs/{ncr_id}/capas", json=capa_data)

    assert response.status_code == 201
    capa_id = UUID(response.json["capa_id"])
    assert response.json == {"capa_id": str(capa_id)}
    _, _, log, update, insert = cursor.execute.call_args_list
    assert log.args[1] == (ncr_id.hex, "investigating", "capa_open", "ncr-service", recorded_at)
    assert update.args[1] == ("capa_open", ncr_id.hex)
    assert insert.args[1] == (
        capa_id.hex, ncr_id.hex, capa_type, "Replace the valve", "DO001", date.fromisoformat(due_date),
    )
    connection.commit.assert_called_once()

def test_add_another_capa(capa_db, capa_data):
    connection, cursor = capa_db
    cursor.fetchone.side_effect = [{"status": "capa_open"}, {"approved_at": datetime(2026, 1, 1)}]
    client = create_app("mysql://localhost/test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 201
    _, _, insert = cursor.execute.call_args_list
    assert "INSERT INTO capa" in insert.args[0]
    connection.commit.assert_called_once()

def test_capa_missing_ncr(capa_db, capa_data):
    connection, cursor = capa_db
    cursor.fetchone.return_value = None
    client = create_app("mysql://localhost/test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 404
    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()

@pytest.mark.parametrize("rca", [None, {"approved_at": None}])
def test_capa_before_approval(capa_db, capa_data, rca):
    connection, cursor = capa_db
    cursor.fetchone.side_effect = [{"status": "contained" if rca is None else "investigating"}, rca]
    client = create_app("mysql://localhost/test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 422
    assert "approved RCA" in response.json["error"]
    assert cursor.execute.call_count == 2
    connection.commit.assert_not_called()

@pytest.mark.parametrize("capa_type, due_date", [
    ("corrective", "2025-12-31"),
    ("corrective", "2026-02-01"),
    ("preventive", "2026-03-03"),
])
def test_due_date_outside_period(capa_db, capa_data, capa_type, due_date):
    connection, cursor = capa_db
    cursor.fetchone.side_effect = [{"status": "investigating"}, {"approved_at": datetime(2026, 1, 1)}]
    capa_data["type"] = capa_type
    capa_data["due_date"] = due_date
    client = create_app("mysql://localhost/test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 422
    assert "due_date" in response.json["error"]
    assert cursor.execute.call_count == 2
    connection.commit.assert_not_called()

@pytest.mark.parametrize("field, value", [
    ("type", "other"),
    ("owner", " "),
    ("action", None),
    ("due_date", None),
    ("due_date", "2026-02-30"),
    ("due_date", "20260131"),
])
def test_invalid_capa(capa_data, field, value):
    capa_data[field] = value
    client = create_app().test_client()
    with patch("mysql.connector.connect") as connect:
        response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 422
    assert field in response.json["error"]
    connect.assert_not_called()

@pytest.mark.parametrize("status", ["verifying", "closed"])
def test_capa_blocked(capa_db, capa_data, status):
    connection, cursor = capa_db
    cursor.fetchone.side_effect = [{"status": status}, {"approved_at": datetime(2026, 1, 1)}]
    client = create_app("mysql://localhost/test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 409
    assert cursor.execute.call_count == 2
    connection.commit.assert_not_called()