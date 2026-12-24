from datetime import date, datetime
from unittest.mock import patch
from uuid import UUID, uuid4
import pytest
from ncr.app import create_app

@pytest.fixture
def capa():
    return {
        "capa_id": uuid4().hex, "capa_status": "implemented",
        "ncr_id": uuid4().hex, "status": "verifying", "owner": "DO001", "item_id": "ITM-1003",
        "effectiveness_check_due": date(2026, 4, 1),
        "recorded_at": datetime(2026, 4, 1),
    }

@pytest.fixture
def effectiveness_db(capa):
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = capa
        yield connection, cursor

@pytest.mark.parametrize("result, status", [
    ("effective", "verified"),
    ("not_effective", "in_progress"),
])
def test_record_effectiveness(effectiveness_db, capa, result, status):
    connection, cursor = effectiveness_db
    cursor.fetchone.side_effect = [capa, {"user_id": "DO001"}]
    data = {"actor_id": "DO001", "result": result, "evidence_ref": "EV-002"}
    client = create_app("ncr_db_test").test_client()
    capa_id = UUID(capa["capa_id"])
    response = client.post(f"/api/v1/capas/{capa_id}/effectiveness", json=data)

    assert response.status_code == 200
    assert response.json == {"status": status}
    _, _, update, log, *ncr_changes = cursor.execute.call_args_list
    assert update.args[1] == (status, result, "EV-002", "DO001", capa["recorded_at"], capa["capa_id"])
    assert log.args[1] == (
        capa["capa_id"], "implemented", status, "DO001", capa["recorded_at"],
    )
    if result == "not_effective":
        rca_update, ncr_log, ncr_update, _, _ = ncr_changes
        assert "needs_revision" in rca_update.args[0]
        assert ncr_log.args[1] == (
            capa["ncr_id"], "verifying", "investigating", "DO001", capa["recorded_at"],
        )
        assert ncr_update.args[1] == ("investigating", capa["ncr_id"])
    else:
        assert ncr_changes == []
    connection.commit.assert_called_once()

@pytest.mark.parametrize("field, value", [
    ("recorded_at", datetime(2026, 3, 31, 23, 59, 59)),
    ("effectiveness_check_due", None),
    ("capa_status", "open"),
    ("capa_status", "verified"),
    ("capa_status", "in_progress"),
    ("status", "closed"),
])
def test_effectiveness_blocked(effectiveness_db, capa, field, value):
    connection, cursor = effectiveness_db
    capa[field] = value
    data = {"actor_id": "DO001", "result": "effective", "evidence_ref": "EV-002"}
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/capas/{uuid4()}/effectiveness", json=data)

    assert response.status_code == 409
    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()

def test_effectiveness_missing_capa(effectiveness_db):
    connection, cursor = effectiveness_db
    cursor.fetchone.return_value = None
    data = {"actor_id": "DO001", "result": "effective", "evidence_ref": "EV-002"}
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/capas/{uuid4()}/effectiveness", json=data)

    assert response.status_code == 404
    connection.commit.assert_not_called()

@pytest.mark.parametrize("data", [
    {"result": "unknown", "evidence_ref": "EV-002"},
    {"evidence_ref": "EV-002"},
    {"result": "effective"},
    {"result": "not_effective", "evidence_ref": " "},
    {"result": "effective", "evidence_ref": 123},
])
def test_invalid_effectiveness(data):
    data["actor_id"] = "DO001"
    client = create_app().test_client()
    with patch("mysql.connector.connect") as connect:
        response = client.post(f"/api/v1/capas/{uuid4()}/effectiveness", json=data)

    assert response.status_code == 422
    connect.assert_not_called()
