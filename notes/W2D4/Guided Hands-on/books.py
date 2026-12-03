
class BankAccount:
    def __init__(self, account_holder, balance=0):
        self.account_holder = account_holder
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit must be positive.")

        self.balance += amount
        self.history.append(f"Deposited: {amount}")

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal must be positive.")

        if amount > self.balance:
            raise ValueError("Insufficient funds.")

        self.balance -= amount
        self.history.append(f"Withdrawn: {amount}")

    def display_history(self):
        for transaction in self.history:
            print(transaction)

#Assert-based checks
account = BankAccount("Arun", 1000)
assert account.balance == 1000

account.deposit(500)
assert account.balance == 1500

account.withdraw(200)
assert account.balance == 1300

assert len(account.history) == 2

assert account.history[0] == "Deposited: 500"
assert account.history[1] == "Withdrawn: 200"

try:
    account.withdraw(2000)
except ValueError:
    assert account.balance == 1300
else:
    assert False, "Expected ValueError for insufficient funds"

try:
    account.deposit(-100)
except ValueError:
    assert account.balance == 1300
else:
    assert False, "Expected ValueError for invalid deposit"

print("All BankAccount checks passed!")
