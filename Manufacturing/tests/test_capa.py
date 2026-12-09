from datetime import date, timedelta

import pytest

from ncr.models import RCA
from ncr.intake.ncr import create_ncr
from ncr.rca import create_rca
from ncr.capa import (
    create_capa,
    approve_capa,
    mark_capa_implemented,
    verify_capa_effectiveness,
)


def create_test_ncr():
    return create_ncr(
        source="incoming",
        item_id="PUMP-401",
        quantity=2,
        severity="major",
        description="Seal defect",
        detected_by="Inspector-01",
        lot_id="LOT-401",
    )


def create_test_rca(ncr):
    return create_rca(
        ncr,
        "5why",
        "Seal defect",
        ["Why 1", "Why 2", "Why 3"],
        "material",
        "Engineer-01",
        "quality_engineer",
    )


def create_test_capa(ncr, action_type="corrective"):
    rca = create_test_rca(ncr)
    return create_capa(
        ncr,
        action_type,
        "Replace defective seal",
        "Engineer-02",
        rca,
    )


def test_create_corrective_capa():
    ncr = create_test_ncr()
    rca = create_test_rca(ncr)

    capa = create_capa(
        ncr, "corrective", "Replace seal", "Engineer-02", rca
    )

    assert capa.ncr_id == ncr.ncr_id
    assert capa.type == "corrective"
    assert capa.owner == "Engineer-02"
    assert capa.status == "open"


def test_corrective_capa_due_date():
    ncr = create_test_ncr()
    rca = create_test_rca(ncr)

    capa = create_capa(
        ncr, "corrective", "Replace seal", "Engineer-02", rca
    )

    assert capa.due_date == rca.approved_at.date() + timedelta(days=30)


def test_preventive_capa_due_date():
    ncr = create_test_ncr()
    rca = create_test_rca(ncr)

    capa = create_capa(
        ncr, "preventive", "Improve inspection", "Engineer-02", rca
    )

    assert capa.due_date == rca.approved_at.date() + timedelta(days=60)


def test_reject_invalid_capa_type():
    ncr = create_test_ncr()
    rca = create_test_rca(ncr)

    with pytest.raises(ValueError, match="CAPA type must be corrective or preventive"):
        create_capa(ncr, "invalid", "Fix defect", "Engineer-02", rca)


def test_reject_unapproved_rca():
    ncr = create_test_ncr()
    rca = RCA(
        ncr.ncr_id, "5why", "Defect",
        ["Why 1", "Why 2", "Why 3"], "material", None
    )

    with pytest.raises(ValueError, match="RCA must be approved"):
        create_capa(ncr, "corrective", "Fix defect", "Engineer-02", rca)


def test_reject_mismatched_rca():
    ncr = create_test_ncr()
    another_ncr = create_test_ncr()
    rca = create_test_rca(another_ncr)

    with pytest.raises(ValueError, match="RCA does not belong"):
        create_capa(ncr, "corrective", "Fix defect", "Engineer-02", rca)


def test_approve_capa():
    ncr = create_test_ncr()
    rca = create_test_rca(ncr)
    capa = create_capa(ncr, "corrective", "Replace seal", "Engineer-02", rca)

    approved_capa = approve_capa(
        capa, rca, "Manager-01", "quality_manager"
    )

    assert approved_capa.approved_by == "Manager-01"
    assert approved_capa.approved_at is not None


def test_reject_wrong_capa_approver_role():
    ncr = create_test_ncr()
    rca = create_test_rca(ncr)
    capa = create_capa(ncr, "corrective", "Replace seal", "Engineer-02", rca)

    with pytest.raises(ValueError, match="Only a quality manager"):
        approve_capa(capa, rca, "Engineer-03", "quality_engineer")


def test_mark_capa_implemented():
    ncr = create_test_ncr()
    capa = create_test_capa(ncr)

    mark_capa_implemented(capa)

    assert capa.status == "implemented"
    assert capa.implemented_at is not None
    assert capa.effectiveness_check_due == date.today() + timedelta(days=90)


def test_verify_effective_capa():
    ncr = create_test_ncr()
    capa = create_test_capa(ncr)
    mark_capa_implemented(capa)

    verify_capa_effectiveness(
        capa,
        ncr,
        "effective",
        "EVIDENCE-001",
        reference_date=capa.effectiveness_check_due,
    )

    assert capa.effectiveness_result == "effective"
    assert capa.evidence_ref == "EVIDENCE-001"


def test_ineffective_capa_reopens_ncr():
    ncr = create_test_ncr()
    ncr.status = "verifying"
    capa = create_test_capa(ncr)
    mark_capa_implemented(capa)

    verify_capa_effectiveness(
        capa,
        ncr,
        "not_effective",
        "EVIDENCE-002",
        reference_date=capa.effectiveness_check_due,
    )

    assert capa.effectiveness_result == "not_effective"
    assert ncr.status == "investigating"


def test_reject_verification_before_implementation():
    ncr = create_test_ncr()
    capa = create_test_capa(ncr)

    with pytest.raises(ValueError, match="CAPA must be implemented first"):
        verify_capa_effectiveness(
            capa, ncr, "effective", "EVIDENCE-003"
        )


def test_reject_invalid_effectiveness_result():
    ncr = create_test_ncr()
    capa = create_test_capa(ncr)
    mark_capa_implemented(capa)

    with pytest.raises(ValueError, match="Result must be effective or not_effective"):
        verify_capa_effectiveness(
            capa, ncr, "pending", "EVIDENCE-004",
            reference_date=capa.effectiveness_check_due,
        )


def test_reject_missing_evidence():
    ncr = create_test_ncr()
    capa = create_test_capa(ncr)
    mark_capa_implemented(capa)

    with pytest.raises(ValueError, match="Evidence reference is required"):
        verify_capa_effectiveness(
            capa, ncr, "effective", "",
            reference_date=capa.effectiveness_check_due,
        )


def test_reject_early_effectiveness_check():
    ncr = create_test_ncr()
    capa = create_test_capa(ncr)
    mark_capa_implemented(capa)

    with pytest.raises(ValueError, match="Effectiveness check date has not arrived"):
        verify_capa_effectiveness(
            capa, ncr, "effective", "EVIDENCE-005",
            reference_date=date.today(),
        )


def test_reject_mismatched_ncr_during_verification():
    ncr = create_test_ncr()
    another_ncr = create_test_ncr()
    capa = create_test_capa(ncr)
    mark_capa_implemented(capa)

    with pytest.raises(ValueError, match="CAPA does not belong to this NCR"):
        verify_capa_effectiveness(
            capa,
            another_ncr,
            "effective",
            "EVIDENCE-006",
            reference_date=capa.effectiveness_check_due,
        )