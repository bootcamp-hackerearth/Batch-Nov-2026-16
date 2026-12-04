### 1. Exceptions

- Exceptions are errors that occur while a program is running.
- `try` contains code that might cause an error.
- `except` handles the error.
- `else` runs when no exception occurs.
- `finally` runs whether an exception occurs or not.
- `raise` is used to manually raise an exception.

### Example

```python
try:
    number = int(input("Enter a number: "))
    print(10 / number)

except ValueError:
    print("Please enter a valid number.")

except ZeroDivisionError:
    print("Cannot divide by zero.")

finally:
    print("Program completed.")
```

### 2. Context Managers

- Context managers manage resources such as files.
- They use the `with` statement.
- They automatically handle resource cleanup when the block finishes.
- This avoids manually closing resources.

### Example

```python
with open("sample.txt", "r") as file:
    content = file.read()
    print(content)
```

The file is automatically closed after the `with` block finishes.

### 3. Type Hints

- Type hints indicate the expected data types of variables, parameters and return values.
- They make code easier to understand.
- They help tools detect possible type-related mistakes.
- Python does not enforce type hints at runtime by default.

### Example

```python
def calculate_total(price: float, quantity: int) -> float:
    return price * quantity
    
total = calculate_total(100.0, 3)
print(total)
```

Here:
- `price: float` indicates that price is expected to be a float.
- `quantity: int` indicates that quantity is expected to be an integer.
- `-> float` indicates the expected return type.