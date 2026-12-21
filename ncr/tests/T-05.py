
from datetime import datetime, timezone, timedelta
from unittest.mock import MagicMock, patch

from app import app


def test_repeat_ncr_detection():

    client = app.test_client()

    # Create mock NCR records
    ncr1 = MagicMock()
    ncr1.ncr_id = "NCR-001"
    ncr1.item_id = "ITEM001"

    ncr2 = MagicMock()
    ncr2.ncr_id = "NCR-002"
    ncr2.item_id = "ITEM001"

    # Create mock RCA records
    rca1 = MagicMock()
    rca1.root_cause_category = "machine"

    rca2 = MagicMock()
    rca2.root_cause_category = "machine"

    mock_db = MagicMock()

    mock_db.query.return_value.join.return_value.filter.return_value.all.return_value = [
        (ncr1, rca1),
        (ncr2, rca2)
    ]

    with patch("routes.repeat_report_route.SessionLocal", return_value=mock_db):

        response = client.get("/api/v1/reports/repeats?days=180")

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["item_id"] == "ITEM001"
    assert data[0]["category"] == "machine"
    assert set(data[0]["ncr_ids"]) == {"NCR-001", "NCR-002"}

    mock_db.close.assert_called_once()
