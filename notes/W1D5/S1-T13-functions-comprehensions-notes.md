## Functions

A function is a reusable block of code defined using `def`.

- **Parameters:** Variables defined in a function.
- **Arguments:** Values passed when calling a function.
- `return`: Sends a value back to the caller.
- Default arguments: Parameters with predefined values.
- `*args`: Accepts multiple positional arguments.
- `**kwargs`: Accepts multiple keyword arguments.
- `lambda`: Creates a small anonymous function.

## Scope

Scope defines where a variable can be accessed.

- **Local:** Defined inside a function.
- **Global:** Defined outside functions.
- **nonlocal:** Refers to a variable in an enclosing function.

- `global`: Allows modifying a global variable inside a function.
- `nonlocal`: Allows modifying a variable in an enclosing function.

## Comprehensions

Comprehensions provide a concise way to create collections from iterables. Comprehensions make collection creation shorter and more readable.

### List Comprehension

Creates a new list.

```python
squares = [x**2 for x in range(5)]
```

### Set Comprehension

Creates a set of unique values.

```python
squares = {x**2 for x in range(5)}
```

### Dictionary Comprehension

Creates a dictionary using key-value pairs.

```python
squares = {x: x**2 for x in range(5)}
```

### Conditional Comprehension

Allows filtering elements using an `if` condition.

```python
even = [x for x in range(10) if x % 2 == 0]
```