class Money:
    def __init__(self, amount):
        self.amount = amount

    def __str__(self):
        return f"₹{self.amount:.2f}"

    def __repr__(self):
        return f"Money({self.amount})"

    def __eq__(self, other):
        return self.amount == other.amount

    def __lt__(self, other):
        return self.amount < other.amount

money_values = [
    Money(500),
    Money(100),
    Money(300),
    Money(100)
]

print("Money:")
print(money_values[0])
print(repr(money_values[0]))

print("Are equal:", money_values[1] == money_values[3])

print("Sorted:", sorted(money_values))

class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):
        return Vector(self.x * scalar, self.y * scalar)

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

vector1 = Vector(10, 5)
vector2 = Vector(3, 2)

print("\nVectors:")
print("Addition:", vector1 + vector2)
print("Subtraction:", vector1 - vector2)
print("Scalar multiplication:", vector1 * 3)