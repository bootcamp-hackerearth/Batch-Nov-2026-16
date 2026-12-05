from dataclasses import replace
import pytest
from ncr.rca.rca import add_rca
from ncr.models import Method, RootCauseCategory, Role, Status
from ncr.exceptions import DomainError

def test_add_rca_creates_and_approves_rca(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    rca = add_rca(
        ncr=ncr,
        method=Method.FIVE_WHY,
        problem_statement="Repeated product dimension defect",
        cause_chain=[
            "Incorrect dimension detected",
            "Machine calibration was incorrect",
            "Calibration was not performed",
        ],
        root_cause_category=RootCauseCategory.MACHINE,
        approved_by="Quality Engineer",
        approver_role=Role.QUALITY_ENGINEER,
    )

    assert rca.ncr_id == ncr.ncr_id
    assert rca.method == Method.FIVE_WHY
    assert rca.approved_by == "Quality Engineer"
    assert rca.approved_at.tzinfo is not None

def test_add_rca_rejects_ncr_outside_investigation(sample_ncr):
    ncr = replace(sample_ncr, status=Status.OPEN)

    with pytest.raises(
        DomainError,
        match="RCA can only be created during investigation",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Quality Engineer",
            approver_role=Role.QUALITY_ENGINEER,
        )

def test_add_rca_rejects_non_quality_engineer_approver(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        DomainError,
        match="Only a Quality Engineer can approve an RCA",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Production Engineer",
            approver_role=Role.PRODUCTION_ENGINEER,
        )

def test_add_rca_rejects_ncr_raiser_as_approver(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        DomainError,
        match="RCA approver cannot be the person who detected the NCR",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by=ncr.detected_by,
            approver_role=Role.QUALITY_ENGINEER,
        )

def test_add_rca_rejects_empty_problem_statement(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        ValueError,
        match="Problem statement cannot be empty",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement=" ",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Quality Engineer",
            approver_role=Role.QUALITY_ENGINEER,
        )

def test_add_rca_rejects_empty_cause_chain(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        ValueError,
        match="Cause chain cannot be empty",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=[],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Quality Engineer",
            approver_role=Role.QUALITY_ENGINEER,
        )

def test_add_rca_rejects_five_why_with_insufficient_cause_levels(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        ValueError,
        match="5-Why requires at least 3 cause levels",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Quality Engineer",
            approver_role=Role.QUALITY_ENGINEER,
        )

def test_add_rca_rejects_empty_approver(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        ValueError,
        match="Approver cannot be empty",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by=" ",
            approver_role=Role.QUALITY_ENGINEER,
        )

def test_add_rca_rejects_invalid_approver_role(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(ValueError, match="Invalid approver role"):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Quality Engineer",
            approver_role="quality_engineer",
        )

def test_add_rca_rejects_invalid_method(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(ValueError, match="Invalid RCA method"):
        add_rca(
            ncr=ncr,
            method="invalid",
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Quality Engineer",
            approver_role=Role.QUALITY_ENGINEER,
        )

def test_add_rca_rejects_empty_cause_entry(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        ValueError,
        match="Cause chain cannot contain empty entries",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", " ", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Quality Engineer",
            approver_role=Role.QUALITY_ENGINEER,
        )

def test_add_rca_rejects_invalid_root_cause_category(sample_ncr):
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(ValueError, match="Invalid root cause category"):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category="invalid",
            approved_by="Quality Engineer",
            approver_role=Role.QUALITY_ENGINEER,
        )
