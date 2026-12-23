
import ncr.capa.capa_route as capa_module
from app import app
from models import NCR, RCA


def test_t02_capa_before_rca_approval(monkeypatch):

    fake_ncr = NCR()
    fake_ncr.ncr_id = "test-ncr-002"

    fake_rca = RCA()
    fake_rca.ncr_id = "test-ncr-002"
    fake_rca.approved_at = None

    class FakeQuery:
        def __init__(self, model):
            self.model = model

        def filter(self, *args, **kwargs):
            return self

        def first(self):
            if self.model == NCR:
                return fake_ncr
            if self.model == RCA:
                return fake_rca
            return None

    class FakeSession:
        def query(self, model):
            return FakeQuery(model)

        def close(self):
            pass

    monkeypatch.setattr(
        capa_module,
        "SessionLocal",
        lambda: FakeSession()
    )

    client = app.test_client()

    response = client.post(
        "/api/v1/ncrs/test-ncr-002/capas",
        json={
            "type": "corrective",
            "action": "Fix the root cause",
            "owner": "department_owner",
            "due_date": "2026-12-30"
        }
    )

    assert response.status_code == 409
    assert response.json["error"] == (
        "RCA must be approved before adding CAPA"
    )

    assert fake_rca.approved_at is None
