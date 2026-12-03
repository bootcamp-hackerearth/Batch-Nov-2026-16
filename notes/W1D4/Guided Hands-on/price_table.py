items = [
    ("Laptop", 55000),
    ("Mouse", 750),
    ("Keyboard", 1500),
    ("Monitor", 12000)
]

print(f"{'Item':<15} {'Price':>10}")
print("-" * 26)

for item, price in items:
    print(f"{item:<15} {price:>10.2f}")