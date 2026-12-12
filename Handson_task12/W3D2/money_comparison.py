class Money:
    def __init__(self, amount):
        self.amount = amount

    def __eq__(self, other):
        return self.amount == other.amount

    def __lt__(self, other):
        return self.amount < other.amount

    def __str__(self):
        return f"₹{self.amount}"


m1 = Money(500)
m2 = Money(300)
m3 = Money(500)

print(m1 == m3)
print(m1 < m2)

money_list = [m1, m2, m3]

sorted_money = sorted(money_list)

print("Sorted amounts:")
for money in sorted_money:
    print(money)