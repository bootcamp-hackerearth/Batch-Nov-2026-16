from dataclasses import replace
import pytest
from ncr.rca.rca import add_rca
from ncr.models import Method, RootCauseCategory, Role, Status
from ncr.exceptions import DomainError, ValidationError

def test_add_rca_creates_and_approves_rca(sample_ncr):
    """Approve a 5-Why RCA for an NCR under investigation.
    The result should link back to that NCR and include the engineer and approval time.
    """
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
    """Try to add an RCA while the NCR is still open.
    The record must first reach investigation.
    """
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
    """Submit an RCA with a different engineering role as approver.
    Approval requires the Quality Engineer role.
    """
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
    """Ask the person who detected the issue to approve the RCA.
    The function must require a different approver.
    """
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

def test_add_rca_rejects_five_why_with_insufficient_cause_levels(sample_ncr):
    """Submit a 5-Why RCA with two causes.
    The method requires at least three cause levels.
        .
    """
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        ValidationError,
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

def test_add_rca_rejects_invalid_approver_role(sample_ncr):
    """Pass the approver role as plain text to the core operation.
    The operation requires a valid Role value.
    """
    ncr = replace(sample_ncr, status=Status.INVESTIGATING)

    with pytest.raises(
        ValidationError,
        match="Invalid approver role",
    ):
        add_rca(
            ncr=ncr,
            method=Method.FIVE_WHY,
            problem_statement="Product dimension defect",
            cause_chain=["Cause one", "Cause two", "Cause three"],
            root_cause_category=RootCauseCategory.MACHINE,
            approved_by="Quality Engineer",
            approver_role="quality_engineer",
        )

@pytest.fixture
def approval(sample_ncr):
    """Provide valid inputs for approving a sample RCA.
    Individual tests can replace one field at a time to check validation.
    """
    return dict(
        ncr=replace(sample_ncr, status=Status.INVESTIGATING),
        method=Method.FIVE_WHY, cause_chain=["first", "second", "third"],
        problem_statement="Defect", root_cause_category=RootCauseCategory.MACHINE,
        approved_by="Engineer", approver_role=Role.QUALITY_ENGINEER,
    )


@pytest.mark.parametrize(("field", "value"), [
    ("approved_by", None), ("approved_by", ""), ("cause_chain", None), ("cause_chain", []),
    ("cause_chain", ["cause", " ", "cause"]), ("method", "unknown"),
    ("root_cause_category", "unknown"), ("problem_statement", " "),
])
def test_invalid_rca_inputs_raise_validation_error(approval, field, value):
    """Replace one valid RCA field with an invalid value.
    Each case should raise a validation error the caller can handle.
    """
    approval[field] = value
    with pytest.raises(ValidationError):
        add_rca(**approval)


def test_approval_preserves_original_cause_chain(approval):
    """Approve an RCA and clear the list originally passed in.
    The approved record should keep its own copy of the causes.
    """
    rca = add_rca(**approval)
    approval["cause_chain"].clear()
    assert rca.cause_chain == ["first", "second", "third"]
