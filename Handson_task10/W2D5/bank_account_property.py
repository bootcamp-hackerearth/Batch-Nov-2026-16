
class BankAccount:
    def __init__(self, holder, balance):
        self.holder = holder
        self._balance = balance

    @property
    def balance(self):
        return self._balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self._balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self._balance:
            raise ValueError("Insufficient funds")
        self._balance -= amount


account = BankAccount("Aravind", 5000)

account.deposit(1000)
account.withdraw(500)

print("Account Holder:", account.holder)
print("Balance:", account.balance)

# Try direct modification
try:
    account.balance = 10000
except AttributeError:
    print("Direct balance modification is not allowed")
