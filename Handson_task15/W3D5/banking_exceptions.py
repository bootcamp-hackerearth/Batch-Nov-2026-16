class InsufficientFundsError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


def deposit(amount):
    if amount <= 0:
        raise InvalidAmountError("Amount must be positive")

    return amount


def withdraw(balance, amount):
    if amount <= 0:
        raise InvalidAmountError("Amount must be positive")

    if amount > balance:
        raise InsufficientFundsError("Insufficient balance")

    return balance - amount