
import ncr.lifecycle.ncr_closure_route as closure_module
from app import app
from models import NCR, User, Containment


def test_t03_close_blocked_when_containment_incomplete(monkeypatch):

    fake_ncr = NCR()
    fake_ncr.ncr_id = "test-ncr-003"
    fake_ncr.status = "verifying"

    fake_user = User()
    fake_user.user_id = "test-manager-003"
    fake_user.role = "quality_manager"

    fake_containment = Containment()
    fake_containment.ncr_id = "test-ncr-003"
    fake_containment.done_at = None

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
            if self.model == Containment:
                return fake_containment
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
        "/api/v1/ncrs/test-ncr-003/close",
        json={
            "closing_note": "Testing blocked closure",
            "actor_id": "test-manager-003"
        }
    )

    assert response.status_code == 422
    assert response.json["error"] == "Containment is not complete"

    assert fake_ncr.status == "verifying"
