from datetime import date, datetime, timezone, timedelta
from decimal import Decimal
from uuid import uuid4
import pytest
from ncr.audit.log import AuditLog
from ncr.models import *

@pytest.fixture
def sample_ncr():
    """Build a valid open NCR for each test that needs one.
    It starts with a known lot and a major defect.
    """
    return NCR(
        ncr_id=uuid4(),
        source=Source.INCOMING,
        item_id="ITEM-001",
        lot_id=uuid4(),
        serial_no=None,
        quantity=Decimal("5"),
        severity=Severity.MAJOR,
        description="Surface defect detected",
        status=Status.OPEN,
        repeat_flag=False,
        detected_at=datetime.now(timezone.utc),
        detected_by="Inspector",
    )

@pytest.fixture
def sample_rca(sample_ncr):
    """Build an approved 5-Why RCA for the sample NCR.
    The cause chain starts with three entries so tests can use it as a valid approval.
    """
    return RCA(
        ncr_id=sample_ncr.ncr_id,
        method=Method.FIVE_WHY,
        problem_statement="Surface defect occurred",
        cause_chain=[
            "Incorrect process",
            "Machine misalignment",
            "Insufficient maintenance",
        ],
        root_cause_category=RootCauseCategory.MACHINE,
        approved_by="Quality Manager",
        approved_at=datetime.now(timezone.utc),
    )

@pytest.fixture
def sample_capa(sample_ncr):
    """Build an open corrective action linked to the sample NCR.
    Implementation time, verification result, and evidence start empty.
    """
    return CAPA(
        capa_id=uuid4(),
        ncr_id=sample_ncr.ncr_id,
        type=CapaType.CORRECTIVE,
        action="Correct machine alignment",
        owner="Quality Engineer",
        due_date=date.today(),
        status=CapaStatus.OPEN,
        implemented_at=None,
        effectiveness_check_due=date.today() + timedelta(days=90),
        effectiveness_result=None,
        evidence_ref=None,
    )

@pytest.fixture
def audit_log(tmp_path, monkeypatch):
    """Set up an audit log with a fresh file path for each test.
    The test writes stay in a temporary directory.
    """
    monkeypatch.setattr(AuditLog, "_instance", None)
    monkeypatch.setattr(AuditLog, "_storage_path", tmp_path / "transition_log.json")
    return AuditLog()
