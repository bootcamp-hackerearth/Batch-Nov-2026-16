class Money:
    def __init__(self, amount, currency="INR"):
        self.amount = amount
        self.currency = currency

    def __str__(self):
        return f"{self.currency} {self.amount}"

    def __repr__(self):
        return f"Money(amount={self.amount}, currency='{self.currency}')"


money = Money(500)

print(money)
print(repr(money))