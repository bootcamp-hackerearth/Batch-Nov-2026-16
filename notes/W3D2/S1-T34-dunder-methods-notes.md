### 1. What are Dunder Methods?
- Dunder means **Double Underscore**.
- These are special methods in Python that start and end with double underscores.
- They allow objects to work with built-in Python operations.
- Dunder methods allow us to customize how our objects behave with Python's built-in functions and operators.

### 2. Common Dunder Methods
- `__init__()` : Initializes an object when it is created.
- `__str__()` : Defines the readable string representation of an object.
- `__repr__()` : Defines the developer-friendly representation of an object.
- `__len__()` : Defines what `len()` returns for an object.
- `__add__()` : Defines how the `+` operator works with objects.
- `__eq__()` : Defines how two objects are compared using `==`.
- `__getitem__()` : Allows objects to support indexing using `[]`.

### 3. How They Work
Python automatically calls these methods when certain operations are performed.

For example:

```python
class Book:
    def __init__(self, title):
        self.title = title

    def __str__(self):
        return self.title

book = Book("Python Basics")

print(book)
```

**Output:**
```text
Python Basics
```

Here, Python automatically calls `__str__()` when `print()` is used.