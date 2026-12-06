
import pytest
from lifecycle.lifecycle import update_ncr_status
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


def test_closure_blocked_when_one_capa_not_effective():

    capas = [
        {"effectiveness_result": "effective"},
        {"effectiveness_result": "not_effective"}
    ]

    all_capas_verified = all(
        capa.get("effectiveness_result") == "effective"
        for capa in capas
    )

    with pytest.raises(LifecycleTransitionError) as error:

        validate_lifecycle_transition(
            current_status="verifying",
            new_status="closed",
            containment_done=True,
            rca_approved=True,
            all_capas_verified=all_capas_verified,
            closing_note="Investigation completed",
            actor_role="quality manager"
        )

    assert error.value.status_code == 422
def test_closure_blocked_when_no_capas_exist():

    capas = []

    all_capas_verified = bool(capas) and all(
        capa.get("effectiveness_result") == "effective"
        for capa in capas
    )

    with pytest.raises(LifecycleTransitionError) as error:

        validate_lifecycle_transition(
            current_status="verifying",
            new_status="closed",
            containment_done=True,
            rca_approved=True,
            all_capas_verified=all_capas_verified,
            closing_note="Investigation completed",
            actor_role="quality manager"
        )

    assert error.value.status_code == 422



def test_update_ncr_status():

    from unittest.mock import patch

    records = [
        {
            "ncr_id": "NCR-001",
            "status": "open"
        }
    ]

    with patch("lifecycle.lifecycle.load_records", return_value=records), \
         patch("lifecycle.lifecycle.save_records") as mock_save:

        result = update_ncr_status("NCR-001", "contained")

        assert result["status"] == "contained"
        mock_save.assert_called_once_with(records)

def test_update_ncr_status_not_found():

    from unittest.mock import patch

    with patch("lifecycle.lifecycle.load_records", return_value=[]):

        import pytest

        with pytest.raises(ValueError, match="NCR not found"):
            update_ncr_status("NCR-999", "contained")

def test_invalid_transition_does_not_save():

    from unittest.mock import patch
    import pytest

    records = [
        {
            "ncr_id": "NCR-001",
            "status": "open"
        }
    ]

    with patch("lifecycle.lifecycle.load_records", return_value=records), \
         patch("lifecycle.lifecycle.save_records") as mock_save:

        with pytest.raises(LifecycleTransitionError):
            update_ncr_status("NCR-001", "closed")

        mock_save.assert_not_called()            