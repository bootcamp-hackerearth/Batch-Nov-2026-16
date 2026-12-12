
# Price Table using f-strings

products = [
    ("Laptop", 55000),
    ("Keyboard", 1500),
    ("Mouse", 750),
    ("Monitor", 12000),
    ("Headphones", 2500)
]

print("=" * 45)
print(f"{'Product':<20}{'Price (Rs.)':>15}")
print("=" * 45)

for product, price in products:
    print(f"{product:<20}{price:>15,.2f}")

print("=" * 45)
