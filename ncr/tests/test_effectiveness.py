
import pytest
from datetime import date

from capa.effectiveness import verify_effectiveness


def valid_capa():
    return {
        "ncr_id": "NCR-001",
        "type": "corrective",
        "action_text": "Fix the root cause",
        "owner": "John",
        "status": "Implemented",
        "implemented_at": date(2026, 12, 1),
        "effectiveness_check_due": date(2027, 3, 1)
    }


# Test 1: Effective CAPA
def test_effective_capa():

    capa = valid_capa()

    result = verify_effectiveness(
        capa,
        owner="John",
        result="effective",
        evidence="INSPECTION-101",
        verified_at=date(2027, 3, 5)
    )

    assert result["effectiveness_result"] == "effective"
    assert result["evidence"] == "INSPECTION-101"


# Test 2: Not effective CAPA
def test_not_effective_capa():

    capa = valid_capa()

    result = verify_effectiveness(
        capa,
        owner="John",
        result="not_effective",
        evidence="INSPECTION-102",
        verified_at=date(2027, 3, 5)
    )

    assert result["effectiveness_result"] == "not_effective"


# Test 3: Verification before due date
def test_verification_before_due_date():

    capa = valid_capa()

    with pytest.raises(ValueError):
        verify_effectiveness(
            capa,
            owner="John",
            result="effective",
            evidence="INSPECTION-101",
            verified_at=date(2027, 2, 20)
        )


# Test 4: Wrong owner
def test_wrong_owner():

    capa = valid_capa()

    with pytest.raises(ValueError):
        verify_effectiveness(
            capa,
            owner="Alex",
            result="effective",
            evidence="INSPECTION-101",
            verified_at=date(2027, 3, 5)
        )


# Test 5: Invalid result
def test_invalid_result():

    capa = valid_capa()

    with pytest.raises(ValueError):
        verify_effectiveness(
            capa,
            owner="John",
            result="pending",
            evidence="INSPECTION-101",
            verified_at=date(2027, 3, 5)
        )


# Test 6: Missing evidence
def test_missing_evidence():

    capa = valid_capa()

    with pytest.raises(ValueError):
        verify_effectiveness(
            capa,
            owner="John",
            result="effective",
            evidence="",
            verified_at=date(2027, 3, 5)
        )
