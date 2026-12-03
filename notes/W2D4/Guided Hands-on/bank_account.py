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


account = BankAccount("Arun", 1000)

account.deposit(500)
account.withdraw(200)

print("Balance:", account.balance)
account.display_history()