import pytest
from banking_cli import calculate_balance, display_balance


@pytest.fixture
def transactions():
    return [
        {"type": "deposit", "amount": 5000},
        {"type": "withdraw", "amount": 1000}
    ]


def test_calculate_balance(transactions):
    assert calculate_balance(transactions) == 4000


@pytest.mark.parametrize(
    "amount, expected",
    [
        (1000, 1000),
        (2500, 2500),
        (5000, 5000)
    ]
)
def test_display_balance(amount, expected, capsys):
    display_balance(amount)

    captured = capsys.readouterr()

    assert captured.out.strip() == f"Current Balance: {expected}"