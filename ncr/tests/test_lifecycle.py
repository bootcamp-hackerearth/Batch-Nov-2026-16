
import pytest

from lifecycle.lifecycle import (
    validate_lifecycle_transition,
    LifecycleTransitionError
)


def test_valid_transition():
    result = validate_lifecycle_transition(
        "open",
        "contained"
    )

    assert result is True


def test_invalid_transition():
    with pytest.raises(LifecycleTransitionError) as error:

        validate_lifecycle_transition(
            "open",
            "closed"
        )

    assert error.value.status_code == 409


def test_successful_closure():
    result = validate_lifecycle_transition(
        "verifying",
        "closed",
        containment_done=True,
        rca_approved=True,
        all_capas_verified=True,
        closing_note="All actions completed successfully",
        actor_role="quality manager"
    )

    assert result is True


def test_closure_without_containment():
    with pytest.raises(LifecycleTransitionError) as error:

        validate_lifecycle_transition(
            "verifying",
            "closed",
            containment_done=False,
            rca_approved=True,
            all_capas_verified=True,
            closing_note="Completed",
            actor_role="quality manager"
        )

    assert error.value.status_code == 422


def test_closure_without_rca_approval():
    with pytest.raises(LifecycleTransitionError) as error:

        validate_lifecycle_transition(
            "verifying",
            "closed",
            containment_done=True,
            rca_approved=False,
            all_capas_verified=True,
            closing_note="Completed",
            actor_role="quality manager"
        )

    assert error.value.status_code == 422


def test_closure_without_capa_verification():
    with pytest.raises(LifecycleTransitionError) as error:

        validate_lifecycle_transition(
            "verifying",
            "closed",
            containment_done=True,
            rca_approved=True,
            all_capas_verified=False,
            closing_note="Completed",
            actor_role="quality manager"
        )

    assert error.value.status_code == 422


def test_closure_without_closing_note():
    with pytest.raises(LifecycleTransitionError) as error:

        validate_lifecycle_transition(
            "verifying",
            "closed",
            containment_done=True,
            rca_approved=True,
            all_capas_verified=True,
            closing_note="",
            actor_role="quality manager"
        )

    assert error.value.status_code == 422


def test_closure_by_unauthorized_actor():
    with pytest.raises(LifecycleTransitionError) as error:

        validate_lifecycle_transition(
            "verifying",
            "closed",
            containment_done=True,
            rca_approved=True,
            all_capas_verified=True,
            closing_note="Completed",
            actor_role="operator"
        )

    assert error.value.status_code == 422


def test_verification_can_return_to_investigation():
    result = validate_lifecycle_transition(
        "verifying",
        "investigating"
    )

    assert result is True
