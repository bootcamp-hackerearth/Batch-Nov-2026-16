class BankAccount:

    def __init__(self, account_holder, balance=0):

        self.account_holder = account_holder
        self.balance = balance
        self.history = []

    # Deposit money
    def deposit(self, amount):

        if amount <= 0:
            raise ValueError("Deposit amount must be positive")

        self.balance += amount

        self.history.append(f"Deposited: {amount}")

        return self.balance

    # Withdraw money
    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")

        if amount > self.balance:
            raise ValueError("Insufficient funds")

        self.balance -= amount

        self.history.append(f"Withdrawn: {amount}")

        return self.balance

    # Display transaction history
    def show_history(self):

        return self.history


# Creating account
account1 = BankAccount("Om", 5000)

account1.deposit(1000)
account1.withdraw(2000)

print("Account holder:", account1.account_holder)
print("Current balance:", account1.balance)
print("Transaction history:", account1.show_history())