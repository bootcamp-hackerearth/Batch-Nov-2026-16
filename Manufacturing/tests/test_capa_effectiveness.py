
from datetime import date

from ncr.intake.ncr import create_ncr
from ncr.rca import create_rca
from ncr.capa import (
    create_capa,
    mark_capa_implemented,
    verify_capa_effectiveness,
)
from ncr.lifecycle import transition_ncr


def test_ineffective_capa_reopens_ncr():
    ncr = create_ncr(
        source="incoming",
        item_id="PUMP-101",
        quantity=2,
        severity="major",
        description="Pump leakage detected",
        detected_by="Inspector-01",
        lot_id="LOT-001",
    )

    rca = create_rca(
        ncr,
        "5why",
        "Pump seal failure",
        ["Why 1", "Why 2", "Why 3"],
        "material",
        "Engineer-01",
        "quality_engineer",
    )

    capa = create_capa(
        ncr=ncr,
        action_type="corrective",
        action="Replace defective seal",
        owner="Engineer-01",
        rca=rca,
    )

    mark_capa_implemented(capa)

    transition_ncr(ncr, "contained")
    transition_ncr(ncr, "investigating")
    transition_ncr(ncr, "capa_open")
    transition_ncr(ncr, "verifying")

    capa.effectiveness_check_due = date.today()

    verify_capa_effectiveness(
        capa=capa,
        ncr=ncr,
        result="not_effective",
        evidence_ref="TEST-REPORT-002",
    )

    assert capa.effectiveness_result == "not_effective"
    assert capa.evidence_ref == "TEST-REPORT-002"
    assert ncr.status == "investigating"
