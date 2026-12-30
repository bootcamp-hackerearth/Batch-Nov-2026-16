from unittest.mock import Mock

import pytest

from ncr.exceptions import AppError, InvalidTransitionError
from ncr.lifecycle.transitions import change_status, validate_transition

STATUSES = ("open", "contained", "investigating", "capa_open", "verifying", "closed")

@pytest.mark.parametrize("current, allowed", [
    ("open", ["contained"]),
    ("contained", ["investigating"]),
    ("investigating", ["capa_open"]),
    ("capa_open", ["verifying"]),
    ("verifying", ["closed", "investigating"]),
    ("closed", []),
])
def test_allowed_transitions(current, allowed):
    for target in STATUSES:
        if target in allowed:
            validate_transition(current, target)
        else:
            with pytest.raises(InvalidTransitionError):
                validate_transition(current, target)

def test_open_to_closed():
    cursor = Mock()
    ncr = {"status": "open"}

    with pytest.raises(InvalidTransitionError) as error:
        change_status(cursor, ncr, "closed", "qa-1")

    assert error.value.status_code == 409
    assert ncr["status"] == "open"
    cursor.execute.assert_not_called()

def test_closure_requires_note():
    cursor = Mock()
    cursor.fetchone.return_value = {"user_id": "QM001", "role": "quality_manager"}
    ncr = {"status": "verifying"}

    with pytest.raises(AppError) as error:
        change_status(cursor, ncr, "closed", "QM001")

    assert error.value.status_code == 422
    assert error.value.code == "CLOSING_NOTE_REQUIRED"
    cursor.execute.assert_called_once()
