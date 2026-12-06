
import pytest
from datetime import date, timedelta

from capa.capa import create_capa, implement_capa, validate_capa


# Test 1: Corrective action within 30 days
def test_corrective_capa_valid_due_date():

    capa = create_capa(
        capa_type="corrective",
        action_text="Fix the root cause",
        owner="John",
        rca_approved_at=date(2026, 12, 5),
        due_date=date(2026, 12, 25),
        ncr_id="NCR-001",
    )

    assert capa["type"] == "corrective"
    assert capa["status"] == "Open"


# Test 2: Corrective action exceeding 30 days
def test_corrective_capa_invalid_due_date():

    with pytest.raises(ValueError):
        create_capa(
            capa_type="corrective",
            action_text="Fix the root cause",
            owner="John",
            rca_approved_at=date(2026, 12, 5),
            due_date=date(2027, 1, 10),
            ncr_id="NCR-001",
        )


# Test 3: Preventive action within 60 days
def test_preventive_capa_valid_due_date():

    capa = create_capa(
        capa_type="preventive",
        action_text="Prevent similar issues elsewhere",
        owner="Alex",
        rca_approved_at=date(2026, 12, 5),
        due_date=date(2027, 1, 20),
        ncr_id="NCR-001",
    )

    assert capa["type"] == "preventive"


# Test 4: Preventive action exceeding 60 days
def test_preventive_capa_invalid_due_date():

    with pytest.raises(ValueError):
        create_capa(
            capa_type="preventive",
            action_text="Prevent similar issues",
            owner="Alex",
            rca_approved_at=date(2026, 12, 5),
            due_date=date(2027, 2, 10),
            ncr_id="NCR-001",
        )


# Test 5: Due date before RCA approval
def test_due_date_before_rca_approval():

    with pytest.raises(ValueError):
        create_capa(
            capa_type="corrective",
            action_text="Fix issue",
            owner="John",
            rca_approved_at=date(2026, 12, 5),
            due_date=date(2026, 12, 4),
            ncr_id="NCR-001",
        )


# Test 6: Calculate effectiveness check date
def test_effectiveness_check_due_date():

    capa = create_capa(
        capa_type="corrective",
        action_text="Fix issue",
        owner="John",
        rca_approved_at=date(2026, 12, 5),
        due_date=date(2026, 12, 25),
        ncr_id="NCR-001",
    )

    capa = implement_capa(
        capa,
        date(2026, 12, 20)
    )

    assert capa["effectiveness_check_due"] == (
        date(2026, 12, 20) + timedelta(days=90)
    )

    assert capa["status"] == "Implemented"


# Test 7: Invalid CAPA type
def test_invalid_capa_type():

    with pytest.raises(ValueError):
        create_capa(
            capa_type="invalid",
            action_text="Test action",
            owner="John",
            rca_approved_at=date(2026, 12, 5),
            due_date=date(2026, 12, 20),
            ncr_id="NCR-001",
        )



# Test 8: Prevent duplicate implementation
def test_capa_already_implemented():

    capa = create_capa(
        capa_type="corrective",
        action_text="Fix issue",
        owner="John",
        rca_approved_at=date(2026, 12, 5),
        due_date=date(2026, 12, 25),
        ncr_id="NCR-001",
    )

    implement_capa(capa, date(2026, 12, 20))

    with pytest.raises(ValueError):
        implement_capa(capa, date(2026, 12, 21))


# Test 9: Valid corrective CAPA
def test_valid_corrective_capa():
    assert validate_capa(
        "corrective",
        "Fix the root cause",
        "John"
    ) is True


# Test 10: Valid preventive CAPA
def test_valid_preventive_capa():
    assert validate_capa(
        "preventive",
        "Prevent similar issues elsewhere",
        "Alex"
    ) is True


# Test 11: Empty action text
def test_empty_action_text():
    with pytest.raises(ValueError):
        validate_capa("corrective", "", "John")


# Test 12: Empty owner
def test_empty_owner():
    with pytest.raises(ValueError):
        validate_capa("corrective", "Fix the root cause", "")


# Test 13: Invalid CAPA type
def test_invalid_capa_type_validation():
    with pytest.raises(ValueError):
        validate_capa("invalid", "Fix the issue", "John")
