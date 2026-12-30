from unittest.mock import patch
import pytest
from ncr.app import create_app
from ncr.intake.ncr import validate_ncr

@pytest.fixture
def ncr_data():
    return {
        "source": "final",
        "item_id": "P-101",
        "quantity": 2,
        "severity": "major",
        "description": "Cracked housing",
        "detected_by": "inspector-3",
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
def saved_ncrs(monkeypatch):
    records = []

    def fake_create_ncr(data, db_name):
        records.append(data)
        return "62f294de-4824-4639-8b45-c69322cbc345"

    monkeypatch.setattr("ncr.api.ncrs.create_ncr", fake_create_ncr)
    return records

def test_create_ncr_failure(ncr_data, saved_ncrs):
    client = create_app().test_client()
    response = client.post("/api/v1/ncrs", json=ncr_data)

    assert response.status_code == 422
    assert response.json == {"code": "INVALID_NCR", "error": "Final source requires a lot_id or serial_no."}
    assert saved_ncrs == []

def test_create_ncr_success(ncr_data, saved_ncrs):
    ncr_data["serial_no"] = "SN-5"
    client = create_app().test_client()
    response = client.post("/api/v1/ncrs", json=ncr_data)

    assert response.status_code == 201
    assert response.json == {
        "ncr_id": "62f294de-4824-4639-8b45-c69322cbc345",
        "status": "open",
    }
    assert saved_ncrs == [ncr_data]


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
