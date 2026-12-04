### 1. What is Testing?
- Testing checks whether the code works as expected.
- It helps identify bugs before the application is delivered.
- Tests can be run repeatedly whenever the code changes.

### 2. What is pytest?
- `pytest` is a Python testing framework.
- It makes writing and running tests simple.
- It automatically discovers test files and test functions.

### 3. Writing Tests
- Test files usually start with `test_`.
- Test functions also start with `test_`.
- Use `assert` to check whether the actual result matches the expected result.

Example:

```python
def add(a: int, b: int) -> int:
    return a + b
```

```python
def test_add():
    assert add(2, 3) == 5
```

### 4. Running Tests

Install pytest:

```bash
python -m pip install pytest
```

Run all tests:

```bash
python -m pytest
```

Run a specific test file:

```bash
python -m pytest tests/test_calculator.py
```

### 5. Important Concepts
- **Test function:** A function that checks a particular behaviour.
- **assert:** Verifies whether a condition is true.
- **Fixture:** Provides reusable setup or data for tests.
- **Test discovery:** pytest automatically finds test files and functions.
- **Test failure:** Indicates that the actual result did not match the expected result.