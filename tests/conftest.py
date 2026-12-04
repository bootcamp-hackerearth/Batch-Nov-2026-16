import pytest
from models import DefectManager, ProductDefect

@pytest.fixture
def sample_manager():
    manager = DefectManager([
        ProductDefect(1, "Scratch", "High", "Surface"),
        ProductDefect(2, "Crack", "Medium", "Assembly"),
        ProductDefect(3, "Leak", "Low", "Surface")
    ])

    return manager