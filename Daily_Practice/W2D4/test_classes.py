from book import Book
from bank_account import BankAccount


# Book class testing

book1 = Book("Python", "John", 2022)

assert book1.title == "Python"
assert book1.author == "John"
assert Book.book_count >= 1

assert Book.validate_year(2022) == True
assert Book.validate_year(-2022) == False


# BankAccount testing

account = BankAccount("Om", 5000)

assert account.balance == 5000

account.deposit(1000)

assert account.balance == 6000

account.withdraw(2000)

assert account.balance == 4000

assert len(account.show_history()) == 2


# Testing insufficient funds

try:
    account.withdraw(10000)

except ValueError:
    print("Insufficient funds error tested successfully")


print("All assertions passed!")