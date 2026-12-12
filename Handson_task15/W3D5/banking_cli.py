def calculate_balance(transactions):
    balance = 0

    for transaction in transactions:
        if transaction["type"] == "deposit":
            balance += transaction["amount"]
        elif transaction["type"] == "withdraw":
            balance -= transaction["amount"]

    return balance


def display_balance(balance):
    print(f"Current Balance: {balance}")