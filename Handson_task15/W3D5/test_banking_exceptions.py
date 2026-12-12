import pytest
from banking_exceptions import (
    deposit,
    withdraw,
    InvalidAmountError,
    InsufficientFundsError
)


def test_valid_deposit():
    assert deposit(1000) == 1000


def test_invalid_deposit():
    with pytest.raises(InvalidAmountError):
        deposit(-100)


def test_insufficient_funds():
    with pytest.raises(InsufficientFundsError):
        withdraw(500, 1000)


def test_valid_withdraw():
    assert withdraw(1000, 300) == 700