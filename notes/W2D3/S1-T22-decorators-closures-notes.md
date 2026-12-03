## 1. Closures

A closure is a function that remembers variables from its enclosing function, even after the enclosing function has finished executing.

```python
def outer():
    message = "Hello"

    def inner():
        print(message)

    return inner

greet = outer()
greet()
```

Here, `inner()` remembers the `message` variable from `outer()`.

## 2. Decorators

A decorator is a function that takes another function, adds extra behaviour to it and returns a function.

It allows us to extend a function without changing its original code.

```python
def decorator(func):
    def wrapper():
        print("Before function")
        func()
        print("After function")

    return wrapper


@decorator
def greet():
    print("Hello!")

greet()
```

The `@decorator` syntax applies the decorator to `greet()`.

- Decorators use functions as arguments and return functions.
- Closures remember variables from an enclosing scope.
- `wrapper()` adds behaviour before or after the original function.
- `@decorator` is shorthand for applying a decorator manually.
