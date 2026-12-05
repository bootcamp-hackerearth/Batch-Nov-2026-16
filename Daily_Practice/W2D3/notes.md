# Python Closures and Decorators
# Python Closures and Decorators

## 1. Closures

A closure is a function that remembers variables from its outer function even after the outer function has finished executing.

Created a multiplier function that returns another function. The inner function remembers the multiplier value from the outer function.

## 2. Logging Decorator

A logging decorator adds messages before and after a function executes.

- `func`: Receives the original function.
- `wrapper()`: Adds extra functionality around the original function.
- `*args`: Accepts positional arguments.
- `**kwargs`: Accepts keyword arguments.
- `@wraps(func)`: Preserves the original function's name and metadata.

## 3. Timed Decorator

A timed decorator calculates how much time a function takes to execute.

- `time.time()`: Gets the current time.
- `start`: Stores the starting time.
- `end`: Stores the ending time.
- `end - start`: Calculates execution time.

## 4. Retry Decorator

A retry decorator executes a function again when it fails.

It contains three nested functions:

- `retry()`: Receives the maximum number of attempts.
- `decorator()`: Receives the original function.
- `wrapper()`: Executes the function and handles retries.

The `try` and `except` blocks handle errors. The loop controls the number of attempts.

## 5. Decorator Testing

Applied logging, timed and retry decorators to a sample function.

Decorators are applied from bottom to top. Each decorator adds extra functionality without modifying the original function.

- Logging displays function execution messages.
- Timed calculates execution time.
- Retry attempts to execute a failed function again.