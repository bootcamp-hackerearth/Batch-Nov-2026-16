from datetime import date, datetime
from unittest.mock import patch
from uuid import UUID, uuid4
import pytest
from ncr.app import create_app

@pytest.fixture
def capa_data():
    return {
        "actor_id": "QE001",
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
        {"status": "approved", "approved_at": datetime(2026, 1, 1, 12)},
        {"user_id": "DO001"}, {"user_id": "QE001"},
    ]
    capa_data["type"] = capa_type
    capa_data["due_date"] = due_date
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/ncrs/{ncr_id}/capas", json=capa_data)

    assert response.status_code == 201
    capa_id = UUID(response.json["capa_id"])
    assert response.json == {"capa_id": str(capa_id)}
    _, _, _, _, log, update, insert = cursor.execute.call_args_list
    assert log.args[1] == (ncr_id.hex, "investigating", "capa_open", "QE001", recorded_at)
    assert update.args[1] == ("capa_open", ncr_id.hex)
    assert insert.args[1] == (
        capa_id.hex, ncr_id.hex, capa_type, "Replace the valve", "DO001", date.fromisoformat(due_date),
    )
    connection.commit.assert_called_once()

def test_add_another_capa(capa_db, capa_data):
    connection, cursor = capa_db
    cursor.fetchone.side_effect = [
        {"status": "capa_open", "recorded_at": datetime(2026, 1, 2)}, {"status": "approved", "approved_at": datetime(2026, 1, 1)},
        {"user_id": "DO001"}, {"user_id": "QE001"},
    ]
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 201
    _, _, _, _, insert = cursor.execute.call_args_list
    assert "INSERT INTO capa" in insert.args[0]
    connection.commit.assert_called_once()

def test_capa_missing_ncr(capa_db, capa_data):
    connection, cursor = capa_db
    cursor.fetchone.return_value = None
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 404
    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()

@pytest.mark.parametrize("rca", [None, {"approved_at": None}])
def test_capa_before_approval(capa_db, capa_data, rca):
    connection, cursor = capa_db
    cursor.fetchone.side_effect = [{"status": "contained" if rca is None else "investigating"}, rca]
    client = create_app("ncr_db_test").test_client()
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
    cursor.fetchone.side_effect = [{"status": "investigating"}, {"status": "approved", "approved_at": datetime(2026, 1, 1)}]
    capa_data["type"] = capa_type
    capa_data["due_date"] = due_date
    client = create_app("ncr_db_test").test_client()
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
    cursor.fetchone.side_effect = [
        {"status": status, "recorded_at": datetime(2026, 1, 2)}, {"status": "approved", "approved_at": datetime(2026, 1, 1)},
        {"user_id": "DO001"}, {"user_id": "QE001"},
    ]
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/ncrs/{uuid4()}/capas", json=capa_data)

    assert response.status_code == 409
    assert cursor.execute.call_count == 4
    connection.commit.assert_not_called()

@pytest.fixture
def implementation_data():
    return {"actor_id": "DO001", "implemented_at": "2026-01-01T12:00:00+05:30", "evidence_ref": "EV-001"}

@pytest.mark.parametrize("status, pending", [("open", True), ("in_progress", False)])
def test_implement_capa(capa_db, implementation_data, status, pending):
    connection, cursor = capa_db
    capa_id = uuid4()
    ncr_id = uuid4().hex
    now = datetime(2026, 1, 1, 12)
    cursor.fetchone.side_effect = [
        {"capa_id": capa_id.hex, "capa_status": status, "ncr_id": ncr_id,
         "status": "capa_open", "recorded_at": now},
        {"status": "approved", "approved_at": datetime(2026, 1, 1)},
        {"user_id": "DO001"},
        {"effectiveness_check_due": date(2026, 4, 1)},
        {"capa_id": uuid4().hex} if pending else None,
    ]
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/capas/{capa_id}/implement", json=implementation_data)

    assert response.status_code == 200
    assert response.json == {"effectiveness_check_due": "2026-04-01"}
    _, _, _, update, log, _, check_pending, *ncr_changes = cursor.execute.call_args_list
    assert update.args[1] == (now, "EV-001", capa_id.hex)
    assert log.args[1] == (capa_id.hex, status, "implemented", "DO001", now)
    assert check_pending.args[1] == (ncr_id,)
    if pending:
        assert ncr_changes == []
    else:
        ncr_log, ncr_update = ncr_changes
        assert ncr_log.args[1] == (ncr_id, "capa_open", "verifying", "DO001", now)
        assert ncr_update.args[1] == ("verifying", ncr_id)
    connection.commit.assert_called_once()

@pytest.mark.parametrize("capa, code", [
    (None, 404),
    ({"capa_status": "implemented"}, 409),
    ({"capa_status": "verified"}, 409),
    ({"capa_status": "closed"}, 409),
    ({"capa_status": "in_progress", "status": "investigating"}, 409),
])
def test_implementation_blocked(capa_db, implementation_data, capa, code):
    connection, cursor = capa_db
    cursor.fetchone.return_value = capa
    client = create_app("ncr_db_test").test_client()
    response = client.post(f"/api/v1/capas/{uuid4()}/implement", json=implementation_data)

    assert response.status_code == code
    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()

@pytest.mark.parametrize("field, value", [
    ("implemented_at", None),
    ("implemented_at", "2026-02-30T12:00:00"),
    ("implemented_at", "not a timestamp"),
    ("implemented_at", "9999-12-31T23:00:00"),
    ("evidence_ref", " "),
    ("evidence_ref", None),
])
def test_invalid_implementation(implementation_data, field, value):
    implementation_data[field] = value
    client = create_app().test_client()
    with patch("mysql.connector.connect") as connect:
        response = client.post(f"/api/v1/capas/{uuid4()}/implement", json=implementation_data)

    assert response.status_code == 422
    assert field in response.json["error"]
    connect.assert_not_called()


def test_empty_capa_report(capa_db):
    connection, cursor = capa_db
    cursor.fetchall.side_effect = [[], [], []]
    response = create_app("ncr_db_test").test_client().get("/api/v1/reports/capa")
    assert response.status_code == 200
    assert response.json == {"reports": [], "users": []}
    connection.commit.assert_not_called()


@pytest.mark.parametrize("status, days", [("open", -1), ("in_progress", 0), ("implemented", None)])
def test_capa_report_deadlines(capa_db, status, days):
    connection, cursor = capa_db
    ncr, capa = uuid4(), uuid4()
    cursor.fetchall.side_effect = [
        [{"ncr_id": ncr.hex, "ncr_status": "capa_open", "rca_status": "approved",
          "approved_at": datetime(2026, 1, 1, 23, 59), "cause_chain": '["Valve"]',
          "repeat_flag": 0, "done_at": None, "created_at": None}],
        [{"user_id": "DO001", "name": "Owner"}],
        [{"ncr_id": ncr.hex, "capa_id": capa.hex, "status": status, "today": date(2026, 1, 2),
          "due_date": date(2026, 1, 1 if days == -1 else 2), "implemented_at": None,
          "effectiveness_check_due": None, "verified_at": None}],
    ]
    response = create_app("ncr_db_test").test_client().get("/api/v1/reports/capa")
    report, = response.json["reports"]
    assert report["due_limits"] == {"corrective": "2026-01-31", "preventive": "2026-03-02"}
    assert report["ncr_id"] == str(ncr) and report["can_add_capa"]
    action, = report["capas"]
    assert action["capa_id"] == str(capa) and action["days_left"] == days
    assert action["can_implement"] is (days is not None)
    assert action["can_check_effectiveness"] is False
    connection.commit.assert_not_called()
