class BankAccount:

    def __init__(self, account_holder, balance=0):

        self.account_holder = account_holder
        self._balance = balance
        self.history = []

    # Read-only property
    @property
    def balance(self):
        return self._balance

    # Deposit money
    def deposit(self, amount):

        if amount <= 0:
            raise ValueError("Amount must be positive")

        self._balance += amount
        self.history.append(f"Deposited: {amount}")

    # Withdraw money
    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Amount must be positive")

        if amount > self._balance:
            raise ValueError("Insufficient funds")

        self._balance -= amount
        self.history.append(f"Withdrawn: {amount}")

    def show_history(self):
        return self.history


account = BankAccount("Om", 5000)

print(account.balance)

account.deposit(1000)

print(account.balance)