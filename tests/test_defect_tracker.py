import pytest
from exceptions import InvalidSeverityError,InvalidStatusError,DefectNotFoundError
from models import ProductDefect 

@pytest.mark.parametrize("severity", ["", "urgent", "low", "5"])
def test_invalid_severity(severity):
    with pytest.raises(InvalidSeverityError):
        ProductDefect(1, "Test", severity, "Surface")

def test_manager_length(sample_manager):
    assert len(sample_manager) ==3

@pytest.mark.parametrize(
    "defect_id, new_status",
    [(1, "In Progress"), (2, "Closed"), (3, "Open")],
)
def test_update_status(sample_manager, defect_id, new_status):
    sample_manager.update_status(defect_id, new_status)
    assert sample_manager.find(defect_id).status ==new_status

def test_invalid_status(sample_manager):
    with pytest.raises(InvalidStatusError):
        sample_manager.update_status(1, "Done")

def test_defect_not_found(sample_manager):
    with pytest.raises(DefectNotFoundError):
        sample_manager.find(99)

def test_delete_defect(sample_manager):
    sample_manager.delete(2)
    assert len(sample_manager) ==2