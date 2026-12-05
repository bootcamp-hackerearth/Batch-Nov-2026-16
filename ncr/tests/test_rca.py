
import pytest

from rca.rca import validate_rca


def valid_5_whys():
    return {
        "method": "5_whys",
        "why_chain": [
            "Why did the component crack?",
            "Because excessive pressure was applied.",
            "Why was excessive pressure applied?",
            "Because the machine setting was incorrect.",
            "Why was the machine setting incorrect?",
            "Because the operator entered the wrong value.",
            "Why did the operator enter the wrong value?",
            "Because the instructions were unclear.",
            "Why were the instructions unclear?",
            "Because the operating procedure was outdated."
        ]
    }


def test_valid_5_whys():
    assert validate_rca(valid_5_whys()) is True


def test_incomplete_5_whys():
    data = valid_5_whys()
    data["why_chain"] = data["why_chain"][:4]

    with pytest.raises(ValueError):
        validate_rca(data)


def test_invalid_rca_method():
    data = valid_5_whys()
    data["method"] = "invalid"

    with pytest.raises(ValueError):
        validate_rca(data)


def test_valid_fishbone():
    data = {
        "method": "fishbone",
        "fishbone": {
            "man": ["Operator error"],
            "machine": ["Incorrect machine setting"],
            "method": ["Outdated procedure"],
            "material": ["Poor quality material"],
            "measurement": ["Incorrect measurement"],
            "environment": ["High temperature"]
        }
    }

    assert validate_rca(data) is True

def test_missing_fishbone_category():
    data = {
        "method": "fishbone",
        "fishbone": {
            "man": ["Operator error"],
            "machine": ["Incorrect setting"]
        }
    }

    with pytest.raises(ValueError):
        validate_rca(data)


def test_empty_fishbone_cause():
    data = {
        "method": "fishbone",
        "fishbone": {
            "man": ["Operator error"],
            "machine": ["Incorrect setting"],
            "method": ["Outdated procedure"],
            "material": ["Poor quality material"],
            "measurement": [],
            "environment": ["High temperature"]
        }
    }

    with pytest.raises(ValueError):
        validate_rca(data)


def test_empty_why_entry():
    data = valid_5_whys()
    data["why_chain"][0] = ""

    with pytest.raises(ValueError):
        validate_rca(data)

