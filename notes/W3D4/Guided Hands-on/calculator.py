class InsufficientFundsError(Exception):
    pass

class InvalidAmountError(Exception):
    pass

class BankAccount:
    def __init__(self, balance: float) -> None:
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive.")

        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive.")

        if amount > self.balance:
            raise InsufficientFundsError("Insufficient account balance.")

        self.balance -= amount

def calculator() -> None:
    try:
        first_number = float(input("Enter first number: "))
        operator = input("Enter operator (+, -, *, /): ")
        second_number = float(input("Enter second number: "))

        if operator == "+":
            result = first_number + second_number
        elif operator == "-":
            result = first_number - second_number
        elif operator == "*":
            result = first_number * second_number
        elif operator == "/":
            result = first_number / second_number
        else:
            raise ValueError("Invalid operator.")

    except ValueError as error:
        print(f"Invalid input: {error}")

    except ZeroDivisionError:
        print("Cannot divide by zero.")

    else:
        print("Result:", result)

    finally:
        print("Calculator operation completed.")

calculator()

account = BankAccount(1000)

try:
    account.deposit(500)
    account.withdraw(200)
    print("\nRemaining balance:", account.balance)

    account.withdraw(2000)

except InvalidAmountError as error:
    print("Invalid amount:", error)
except InsufficientFundsError as error:
    print("Transaction failed:", error)
finally:
    print("Bank transaction completed.")