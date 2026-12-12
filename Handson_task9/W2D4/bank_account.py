
class BankAccount:
    def __init__(self, holder, balance):
        self.holder = holder
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")

        self.balance += amount
        self.history.append(f"Deposited: {amount}")

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")

        if amount > self.balance:
            raise ValueError("Insufficient funds")

        self.balance -= amount
        self.history.append(f"Withdrawn: {amount}")


account = BankAccount("Aravind", 5000)

account.deposit(1000)
account.withdraw(2000)

print("Account Holder:", account.holder)
print("Balance:", account.balance)
print("Transaction History:", account.history)
