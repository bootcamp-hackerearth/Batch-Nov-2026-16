
import pytest

from ncr.intake.ncr import create_ncr
from ncr.lifecycle import (
    transition_ncr,
    validate_ncr_transition,
    LifecycleTransitionError,
)


def create_test_ncr():
    return create_ncr(
        source="incoming",
        item_id="PUMP-201",
        quantity=1,
        severity="major",
        description="Surface defect",
        detected_by="Inspector-01",
        lot_id="LOT-201",
    )


def test_valid_ncr_transition():
    ncr = create_test_ncr()

    transition_ncr(ncr, "contained")

    assert ncr.status == "contained"


def test_invalid_ncr_transition():
    with pytest.raises(LifecycleTransitionError):
        validate_ncr_transition("open", "closed")


def test_closure_rejected_without_containment():
    with pytest.raises(
        LifecycleTransitionError,
        match="Containment is not complete",
    ):
        validate_ncr_transition(
            "verifying",
            "closed",
            containment_done=False,
            rca_approved=True,
            all_capas_effective=True,
            closing_note="Ready to close",
            actor_role="quality_manager",
        )


def test_closure_rejected_without_rca_approval():
    with pytest.raises(
        LifecycleTransitionError,
        match="RCA is not approved",
    ):
        validate_ncr_transition(
            "verifying",
            "closed",
            containment_done=True,
            rca_approved=False,
            all_capas_effective=True,
            closing_note="Ready to close",
            actor_role="quality_manager",
        )


def test_closure_rejected_without_effective_capas():
    with pytest.raises(
        LifecycleTransitionError,
        match="All CAPAs must be verified effective",
    ):
        validate_ncr_transition(
            "verifying",
            "closed",
            containment_done=True,
            rca_approved=True,
            all_capas_effective=False,
            closing_note="Ready to close",
            actor_role="quality_manager",
        )


def test_closure_rejected_without_closing_note():
    with pytest.raises(
        LifecycleTransitionError,
        match="Closing note is required",
    ):
        validate_ncr_transition(
            "verifying",
            "closed",
            containment_done=True,
            rca_approved=True,
            all_capas_effective=True,
            closing_note="",
            actor_role="quality_manager",
        )


def test_closure_rejected_for_wrong_role():
    with pytest.raises(
        LifecycleTransitionError,
        match="Only a quality manager can close an NCR",
    ):
        validate_ncr_transition(
            "verifying",
            "closed",
            containment_done=True,
            rca_approved=True,
            all_capas_effective=True,
            closing_note="Ready to close",
            actor_role="inspector",
        )


def test_successful_ncr_closure():
    ncr = create_test_ncr()
    ncr.status = "verifying"

    transition_ncr(
        ncr,
        "closed",
        containment_done=True,
        rca_approved=True,
        all_capas_effective=True,
        closing_note="All checks passed",
        actor_role="quality_manager",
    )

    assert ncr.status == "closed"
