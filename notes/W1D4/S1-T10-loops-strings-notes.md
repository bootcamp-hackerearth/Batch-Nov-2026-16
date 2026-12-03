## Loops

Loops are used to execute a block of code repeatedly.

- `for`: Iterates over an iterable.
- `while`: Executes as long as a condition is true.
- `range()`: Generates a sequence of numbers.

### Loop Control

- `break`: Terminates the loop.
- `continue`: Skips the current iteration.
- `pass`: Acts as a placeholder.

### Nested Loops

A loop inside another loop is called a nested loop.

## String Handling

A string is an immutable sequence of characters enclosed in single, double or triple quotes. Strings are immutable, meaning their characters cannot be changed directly after creation.

### String Operations

- **Concatenation (`+`):** Joins two strings.
- **Repetition (`*`):** Repeats a string.
- **Indexing:** Accesses individual characters using their position.
- **Slicing:** Extracts a portion of a string.
- **Membership (`in`):** Checks whether a substring exists.

### Common String Methods

- `lower()`: Converts to lowercase.
- `upper()`: Converts to uppercase.
- `strip()`: Removes leading and trailing whitespace.
- `replace()`: Replaces a substring.
- `split()`: Splits a string into a list.
- `join()`: Joins iterable elements into a string.
- `find()`: Returns the position of a substring, or `-1` if not found.
- `count()`: Counts occurrences of a substring.

### String Formatting

- **f-strings:** Insert variables and expressions directly into strings.
- `format()`: Inserts values using placeholders.

```python
name = "Ashwin"
print(f"Hello, {name}")
```

### Escape Characters

Used to represent special characters inside strings.

- `\n`: New line.
- `\t`: Tab.
- `\\`: Backslash.
- `\'`: Single quote.
- `\"`: Double quote.