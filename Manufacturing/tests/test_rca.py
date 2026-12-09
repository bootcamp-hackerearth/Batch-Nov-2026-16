
import pytest

from ncr.intake.ncr import create_ncr
from ncr.rca import create_rca


def create_test_ncr():
    return create_ncr(
        source="incoming",
        item_id="PUMP-301",
        quantity=2,
        severity="major",
        description="Material defect",
        detected_by="Inspector-01",
        lot_id="LOT-301",
    )


def test_create_valid_rca():
    ncr = create_test_ncr()

    rca = create_rca(
        ncr,
        "5why",
        "Material defect",
        ["Why 1", "Why 2", "Why 3"],
        "material",
        "Engineer-01",
        "quality_engineer",
    )

    assert rca.ncr_id == ncr.ncr_id
    assert rca.root_cause_category == "material"
    assert rca.approved_by == "Engineer-01"
    assert rca.approved_at is not None


def test_invalid_rca_method():
    ncr = create_test_ncr()

    with pytest.raises(ValueError, match="Method must be 5why or fishbone"):
        create_rca(
            ncr, "invalid", "Defect",
            ["Why 1", "Why 2", "Why 3"],
            "material", "Engineer-01", "quality_engineer"
        )


def test_five_why_requires_three_levels():
    ncr = create_test_ncr()

    with pytest.raises(ValueError, match="at least 3 levels"):
        create_rca(
            ncr, "5why", "Defect",
            ["Why 1", "Why 2"],
            "material", "Engineer-01", "quality_engineer"
        )


def test_invalid_root_cause_category():
    ncr = create_test_ncr()

    with pytest.raises(ValueError, match="Invalid root cause category"):
        create_rca(
            ncr, "5why", "Defect",
            ["Why 1", "Why 2", "Why 3"],
            "unknown", "Engineer-01", "quality_engineer"
        )


def test_wrong_rca_approver_role():
    ncr = create_test_ncr()

    with pytest.raises(ValueError, match="Only a quality engineer"):
        create_rca(
            ncr, "5why", "Defect",
            ["Why 1", "Why 2", "Why 3"],
            "material", "Engineer-01", "inspector"
        )


def test_ncr_raiser_cannot_approve_own_rca():
    ncr = create_test_ncr()

    with pytest.raises(ValueError, match="cannot approve their own RCA"):
        create_rca(
            ncr, "5why", "Defect",
            ["Why 1", "Why 2", "Why 3"],
            "material", "Inspector-01", "quality_engineer"
        )
