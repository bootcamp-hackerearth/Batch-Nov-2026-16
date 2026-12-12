
from bank_account import BankAccount

# Create an account
account = BankAccount("Aravind", 5000)

# Test initial balance
assert account.balance == 5000

# Test deposit
account.deposit(1000)
assert account.balance == 6000

# Test withdrawal
account.withdraw(2000)
assert account.balance == 4000

# Test transaction history
assert len(account.history) == 2

# Test insufficient funds
try:
    account.withdraw(10000)
except ValueError:
    print("Insufficient funds test passed")
else:
    assert False, "Expected ValueError"

print("All BankAccount tests passed!")
