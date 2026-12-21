
from datetime import date, timedelta
from unittest.mock import MagicMock, patch

from app import app
from models import TransitionLog


def test_audit_trail_created_for_capa_verification():

    client = app.test_client()

    # Mock CAPA
    capa = MagicMock()
    capa.capa_id = "CAPA-001"
    capa.ncr_id = "NCR-001"
    capa.owner = "quality_engineer"
    capa.status = "implemented"
    capa.effectiveness_check_due = date.today() - timedelta(days=1)

    # Mock NCR
    ncr = MagicMock()
    ncr.ncr_id = "NCR-001"

    # Mock database
    mock_db = MagicMock()

    capa_query = MagicMock()
    capa_query.filter.return_value.first.return_value = capa

    ncr_query = MagicMock()
    ncr_query.filter.return_value.first.return_value = ncr

    mock_db.query.side_effect = [capa_query, ncr_query]

    with patch(
        "routes.capa_effectiveness_route.SessionLocal",
        return_value=mock_db
    ):
        response = client.post(
            "/api/v1/capas/CAPA-001/effectiveness",
            json={
                "result": "effective",
                "evidence_ref": "EVIDENCE-001"
            }
        )

    assert response.status_code == 200
    assert response.get_json()["status"] == "verified"

    # Verify audit log was inserted
    audit_log = mock_db.add.call_args[0][0]

    assert isinstance(audit_log, TransitionLog)
    assert audit_log.entity == "capa"
    assert audit_log.entity_id == "CAPA-001"
    assert audit_log.from_status == "implemented"
    assert audit_log.to_status == "verified"
    assert audit_log.actor == "quality_engineer"
    assert audit_log.at is not None

    mock_db.commit.assert_called_once()
    mock_db.close.assert_called_once()
