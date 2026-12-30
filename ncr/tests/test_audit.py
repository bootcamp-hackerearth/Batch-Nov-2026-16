from unittest.mock import patch

import pytest

from ncr.app import create_app
from ncr.audit.report import csv_value


@pytest.mark.parametrize("query", [
    "entity=rca", "page=0", "page=-1", "page=xyz", "start=invalid", "end=2026-03-01",
    "start=2026-03-02T00:00:00Z&end=2026-03-01T00:00:00Z",
])
def test_invalid_audit_filter(query):
    client = create_app("ncr_db_test").test_client()
    with patch("mysql.connector.connect") as connect:
        assert client.get("/api/v1/reports/audit?" + query).status_code == 422
        if not query.startswith("page"):
            assert client.get("/api/v1/reports/audit.csv?" + query).status_code == 422
        connect.assert_not_called()


def test_audit_csv_escapes_spreadsheet_formulas():
    assert csv_value(" =1+2") == "' =1+2"
    assert csv_value("ITM-1006") == "ITM-1006"


def test_audit_report_is_read_only():
    client = create_app("ncr_db_test").test_client()
    for method in ("POST", "PUT", "PATCH", "DELETE"):
        assert client.open("/api/v1/reports/audit", method=method).status_code == 405
