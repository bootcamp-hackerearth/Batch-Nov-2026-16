
import ncr.lifecycle.ncr_closure_route as closure_module
from app import app
from models import NCR, User


def test_t01_invalid_transition_open_to_closed(monkeypatch):

    # Fake NCR currently in open status
    fake_ncr = NCR()
    fake_ncr.ncr_id = "test-ncr-001"
    fake_ncr.status = "open"

    # Fake user with quality_manager role
    fake_user = User()
    fake_user.user_id = "test-manager-001"
    fake_user.role = "quality_manager"

    class FakeQuery:
        def __init__(self, model):
            self.model = model

        def filter(self, *args, **kwargs):
            return self

        def first(self):
            if self.model == NCR:
                return fake_ncr
            if self.model == User:
                return fake_user
            return None

    class FakeSession:
        def query(self, model):
            return FakeQuery(model)

        def close(self):
            pass

    monkeypatch.setattr(
        closure_module,
        "SessionLocal",
        lambda: FakeSession()
    )

    client = app.test_client()

    response = client.post(
        "/api/v1/ncrs/test-ncr-001/close",
        json={
            "closing_note": "Testing invalid transition",
            "actor_id": "test-manager-001"
        }
    )

    assert response.status_code == 409
    assert response.json["error"] == (
        "NCR must be in verifying status before closure"
    )

    # Confirm NCR status was not changed
    assert fake_ncr.status == "open"
