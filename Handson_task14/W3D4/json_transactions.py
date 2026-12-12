import json

transactions = [
    {"type": "Deposit", "amount": 5000},
    {"type": "Withdrawal", "amount": 2000},
    {"type": "Deposit", "amount": 1000}
]

# Store transactions in JSON file
with open("transactions.json", "w") as file:
    json.dump(transactions, file, indent=4)

print("Transactions saved successfully!")

# Read transactions from JSON file
with open("transactions.json", "r") as file:
    saved_transactions = json.load(file)

print("\nTransaction History:")

for transaction in saved_transactions:
    print(transaction["type"], "-", transaction["amount"])