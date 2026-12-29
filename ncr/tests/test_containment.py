from datetime import datetime, timedelta
from unittest.mock import patch
from uuid import uuid4
import pytest
from ncr.app import create_app

@pytest.fixture
def containment_data():
    return {"actor_id": "QE001", "action": "Isolate batch", "owner": "DO001", "lot_hold": False}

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

    client = create_app("ncr_db_test").test_client()
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [{
            "ncr_id": ncr_id.hex, "status": "open", "severity": severity,
            "detected_at": detected_at, "recorded_at": done_at,
        }, {"user_id": "DO001"}, {"user_id": "QE001"}]
        cursor.rowcount = 1
        response = client.post(f"/api/v1/ncrs/{ncr_id}/containment", json=containment_data)

    if late:
        assert response.status_code == 422
        assert response.json == {"status": "contained", "late": True}
    else:
        assert response.status_code == 200
        assert response.json == {"status": "contained"}

    _, owner, actor, log, update, save = cursor.execute.call_args_list
    assert owner.args[1] == ("DO001",)
    assert actor.args[1] == ("QE001",)
    if severity == "critical":
        assert "UPDATE containment" in save.args[0]
        assert "lot_hold = TRUE" in save.args[0]
        assert save.args[1] == ("Isolate batch", "DO001", done_at, ncr_id.hex)
    else:
        deadline = detected_at + timedelta(hours=hours)
        assert save.args[1] == (ncr_id.hex, "Isolate batch", "DO001", deadline, done_at, False)
    assert update.args[1] == ("contained", ncr_id.hex)
    assert log.args[1] == (ncr_id.hex, "open", "contained", "QE001", done_at)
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
    client = create_app("ncr_db_test").test_client()
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [ncr, {"user_id": "DO001"}, {"user_id": "QE001"}]
        response = client.post(f"/api/v1/ncrs/{uuid4()}/containment", json=containment_data)

    assert response.status_code == code
    assert cursor.execute.call_count == (1 if ncr is None else 3)
    connection.commit.assert_not_called()


@pytest.fixture
def containment_reports():
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        yield create_app("ncr_db_test").test_client(), cursor
        connection.commit.assert_not_called()


def test_pending_deadlines_and_automatic_hold(containment_reports):
    client, cursor = containment_reports
    detected = datetime(2026, 1, 1)
    major, critical = uuid4(), uuid4()
    cursor.fetchall.return_value = [
        {"ncr_id": major.hex, "severity": "major", "detected_at": detected,
         "lot_hold": None, "due_at": None},
        {"ncr_id": critical.hex, "severity": "critical", "detected_at": detected,
         "lot_hold": 1, "due_at": detected + timedelta(hours=24)},
    ]
    response = client.get("/api/v1/reports/containment?view=pending")
    assert response.status_code == 200
    assert [row["ncr_id"] for row in response.json] == [str(critical), str(major)]
    assert response.json[0]["lot_hold"] is True
    assert response.json[1]["lot_hold"] is False
    assert response.json[1]["due_at"] == "2026-01-04T00:00:00.000000Z"
    assert "n.status = 'open'" in cursor.execute.call_args.args[0]


@pytest.mark.parametrize("offset, late", [(0, False), (1, True)])
@pytest.mark.parametrize("eligible", [True, False])
def test_containment_history(containment_reports, offset, late, eligible):
    client, cursor = containment_reports
    due = datetime(2026, 1, 2)
    cursor.fetchall.return_value = [{
        "ncr_id": uuid4().hex, "owner": "DO001", "recorded_by": "QE001",
        "due_at": due, "done_at": due + timedelta(microseconds=offset),
        "lot_hold": 0, "action": "Isolate batch", "can_add_rca": int(eligible),
    }]
    response = client.get("/api/v1/reports/containment?view=history")
    assert response.status_code == 200
    row = response.json[0]
    assert row["late"] is late
    assert row["can_add_rca"] is eligible
    assert row["owner"] == "DO001" and row["recorded_by"] == "QE001"
    assert row["done_at"].endswith("Z")
    assert "c.done_at IS NOT NULL" in cursor.execute.call_args.args[0]


def test_invalid_containment_view(containment_reports):
    client, cursor = containment_reports
    response = client.get("/api/v1/reports/containment?view=invalid")
    assert response.status_code == 400
    cursor.execute.assert_not_called()
