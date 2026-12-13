
import pytest

from app import create_app
from config import Config
from extensions import db

# Import all models so SQLAlchemy registers their tables
from intake.ncr import NCR
from containment.containment import Containment
from rca.rca import RCA
from capa.capa import CAPA
from audit.log import TransitionLog
from containment.hold import LotHold
from notifications.notification import Notification


@pytest.fixture
def app():

    # Build the test database URL using the existing credentials
    test_database_uri = (
        Config.SQLALCHEMY_DATABASE_URI.rsplit("/", 1)[0]
        + "/ncr_test"
    )

    # Apply test configuration before initializing SQLAlchemy
    test_app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": test_database_uri
    })

    with test_app.app_context():

        # Verify that tests are using the correct database
        assert db.engine.url.database == "ncr_test"

        db.create_all()

        yield test_app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
