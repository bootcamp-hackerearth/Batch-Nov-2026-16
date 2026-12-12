class BankAccount:
    def __init__(self, holder: str, balance: float) -> None:
        self.holder: str = holder
        self.balance: float = balance

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Amount must be positive.")

        self.balance += amount
        return self.balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Amount must be positive.")

        if amount > self.balance:
            raise ValueError("Insufficient balance.")

        self.balance -= amount
        return self.balance

    def display_balance(self) -> None:
        print(f"{self.holder}'s balance: {self.balance}")


account = BankAccount("Aravind", 5000.0)

account.deposit(1000.0)
account.withdraw(2000.0)
account.display_balance()