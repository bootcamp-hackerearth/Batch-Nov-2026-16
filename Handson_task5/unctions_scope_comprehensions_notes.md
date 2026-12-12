# S1-T13: Functions, Scope & Comprehensions

## 1. Functions
A function is a reusable block of code that performs a specific task.

```python
def calculate_total(a, b):
    return a + b

print(calculate_total(10, 20))
```

## 2. Function Arguments
- Positional arguments
- Keyword arguments
- Default arguments
- Variable-length arguments (*args and **kwargs)

## 3. Return Statement
The return statement sends a result back from a function.

## 4. Docstrings
Docstrings describe the purpose of a function.

```python
def add(a, b):
    """Returns the sum of two numbers."""
    return a + b
```

## 5. Variable Scope

### Local Scope
A variable declared inside a function.

### Global Scope
A variable declared outside a function.

### global Keyword
Used to modify a global variable inside a function.

### nonlocal Keyword
Used to modify a variable in an enclosing function.

## 6. Comprehensions

Comprehensions provide a short way to create collections.

### List Comprehension
```python
squares = [x*x for x in range(1, 6)]
```

### Dictionary Comprehension
```python
squares = {x: x*x for x in range(1, 6)}
```

### Set Comprehension
```python
numbers = {x for x in [1, 2, 2, 3, 3]}
```

### Conditional Comprehension
```python
even = [x for x in range(1, 11) if x % 2 == 0]
```

## 7. Application in MFG-CP-04
- Functions organize NCR and CAPA operations.
- Scope controls where variables can be accessed.
- Comprehensions help filter and process NCR records.
- Docstrings make project functions easier to understand.