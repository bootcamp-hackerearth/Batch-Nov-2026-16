class InsufficientFundsError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


class BankAccount:
    def __init__(self, balance):
        self.balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive.")

        self.balance += amount
        print("Deposited:", amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive.")

        if amount > self.balance:
            raise InsufficientFundsError("Insufficient account balance.")

        self.balance -= amount
        print("Withdrawn:", amount)


account = BankAccount(5000)

try:
    account.deposit(1000)
    account.withdraw(2000)
    account.withdraw(10000)

except InvalidAmountError as error:
    print("Invalid Amount:", error)

except InsufficientFundsError as error:
    print("Transaction Error:", error)

print("Final Balance:", account.balance)