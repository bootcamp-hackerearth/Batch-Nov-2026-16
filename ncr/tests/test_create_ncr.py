from datetime import datetime
from unittest.mock import patch
from uuid import UUID
import pytest
from ncr.app import create_app
from ncr.intake.ncr import validate_ncr

@pytest.fixture
def ncr_data():
    return {
        "source": "final",
        "item_id": "ITM-1003",
        "quantity": 2,
        "severity": "major",
        "description": "Cracked housing",
        "detected_by": "INS001",
    }

def test_final_lot(ncr_data):
    ncr_data["lot_id"] = "62f294de-4824-4639-8b45-c69322cbc345"

    assert validate_ncr(ncr_data) is None

def test_incoming_no_ids(ncr_data):
    ncr_data["source"] = "incoming"

    assert validate_ncr(ncr_data) is None

def test_final_both_ids(ncr_data):
    ncr_data["lot_id"] = "62f294de-4824-4639-8b45-c69322cbc345"
    ncr_data["serial_no"] = "SN-5"

    assert validate_ncr(ncr_data) is None

def test_blank_ids(ncr_data):
    ncr_data["lot_id"] = None
    ncr_data["serial_no"] = "   "

    assert validate_ncr(ncr_data) == "Final source requires a lot_id or serial_no."

@pytest.mark.parametrize("field, value", [
    ("source", "unknown"),
    ("item_id", " "),
    ("item_id", None),
    ("item_id", 1003),
    ("item_id", "A" * 21),
    ("severity", "high"),
    ("description", " "),
    ("lot_id", "bad-id"),
    ("serial_no", 123),
    ("quantity", None),
    ("quantity", 1.0001),
    ("quantity", 1000000000),
])
def test_invalid_field(ncr_data, field, value):
    ncr_data["serial_no"] = "SN-5"
    ncr_data[field] = value

    assert validate_ncr(ncr_data) is not None

@pytest.fixture
def intake_db():
    with patch("mysql.connector.connect") as connect:
        connection = connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        yield connection, cursor

def test_create_ncr_failure(ncr_data):
    with patch("mysql.connector.connect") as connect:
        response = create_app().test_client().post("/api/v1/ncrs", json=ncr_data)

    assert response.status_code == 422
    assert response.json == {"code": "INVALID_NCR", "error": "Final source requires a lot_id or serial_no."}
    connect.assert_not_called()

def test_create_ncr_success(ncr_data, intake_db):
    connection, cursor = intake_db
    cursor.fetchone.side_effect = [{"user_id": "INS001"}, {"item_id": "ITM-1003"}]
    ncr_data.update(item_id=" itm-1003 ", serial_no="SN-5")
    response = create_app("ncr_db_test").test_client().post("/api/v1/ncrs", json=ncr_data)

    assert response.status_code == 201
    assert response.json["status"] == "open"
    _, lookup, insert = cursor.execute.call_args_list
    assert "FROM item_master" in lookup.args[0] and lookup.args[1] == ("itm-1003",)
    assert insert.args[1] == (
        UUID(response.json["ncr_id"]).hex, "final", "ITM-1003", None, "SN-5", 2, "major", "Cracked housing", "INS001",
    )
    connection.commit.assert_called_once()

def test_unknown_item_prevents_critical_intake(ncr_data, intake_db):
    connection, cursor = intake_db
    cursor.fetchone.side_effect = [{"user_id": "INS001"}, None]
    ncr_data.update(item_id="ITM-9999", severity="critical", serial_no="SN-5")
    with patch("ncr.intake.ncr.hold_critical_lot") as hold:
        response = create_app("ncr_db_test").test_client().post("/api/v1/ncrs", json=ncr_data)

    assert response.status_code == 422
    assert response.json == {"code": "INVALID_NCR", "error": "Unknown item_id."}
    assert all(call.args[0].strip().startswith("SELECT") for call in cursor.execute.call_args_list)
    hold.assert_not_called()
    connection.commit.assert_not_called()

@pytest.mark.parametrize("items", [
    [],
    [{"item_id": "ITM-1003", "description": "Housing casting HC-35", "item_family": "Castings"}],
])
def test_list_items(items, intake_db):
    connection, cursor = intake_db
    cursor.fetchall.return_value = items
    response = create_app("ncr_db_test").test_client().get("/api/v1/items")
    assert response.status_code == 200 and response.json == items
    assert "FROM item_master ORDER BY item_id" in cursor.execute.call_args.args[0]
    connection.commit.assert_not_called()

@pytest.mark.parametrize("empty", [True, False])
def test_list_ncrs(empty, intake_db):
    connection, cursor = intake_db
    report = {
        "ncr_id": "62f294de482446398b45c69322cbc345", "source": "incoming",
        "item_id": "ITM-1006", "description": "Shaft out of tolerance",
        "severity": "critical", "status": "open", "detected_by": "INS001",
        "detected_at": datetime(2026, 12, 28, 10, 45),
    }
    cursor.fetchall.return_value = [] if empty else [report.copy()]
    response = create_app("ncr_db_test").test_client().get("/api/v1/ncrs")

    assert response.status_code == 200
    expected = dict(report, ncr_id="62f294de-4824-4639-8b45-c69322cbc345",
                    detected_at="2026-12-28T10:45:00Z")
    assert response.json == ([] if empty else [expected])
    assert "ORDER BY detected_at DESC, ncr_id DESC" in cursor.execute.call_args.args[0]
    connection.commit.assert_not_called()


@pytest.mark.parametrize("quantity", [-5, 0, "-0.001", "0.000"])
def test_reject_nonpositive_quantity(ncr_data, quantity):
    ncr_data.update(quantity=quantity, serial_no="SN-5")
    with patch("mysql.connector.connect") as connect:
        response = create_app().test_client().post("/api/v1/ncrs", json=ncr_data)
    assert response.status_code == 422
    assert response.json == {"code": "INVALID_NCR", "error": "quantity must be greater than zero."}
    connect.assert_not_called()


@pytest.mark.parametrize("quantity", [0.001, 999999999.999])
def test_quantity_boundaries(ncr_data, quantity):
    ncr_data.update(quantity=quantity, serial_no="SN-5")
    assert validate_ncr(ncr_data) is None


def test_critical_incoming_requires_identifier(ncr_data):
    ncr_data.update(source="incoming", severity="critical", serial_no=" ")
    assert validate_ncr(ncr_data)
    ncr_data["serial_no"] = "SN-300"
    assert validate_ncr(ncr_data) is None


@pytest.mark.parametrize("field,value", [
    ("description", "a" * 1201), ("serial_no", "\u200b"), ("description", "bad\x00text"),
])
def test_unsafe_or_oversized_input(ncr_data, field, value):
    ncr_data.update(serial_no="SN-300")
    ncr_data[field] = value
    with patch("mysql.connector.connect") as connect:
        response = create_app().test_client().post("/api/v1/ncrs", json=ncr_data)
        assert response.status_code == 422 and response.json["code"] == "INVALID_TEXT"
        connect.assert_not_called()
