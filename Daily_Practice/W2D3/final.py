import time
from functools import wraps


# Logging decorator
def logging_decorator(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        print(f"Calling {func.__name__}")

        result = func(*args, **kwargs)

        print(f"Finished {func.__name__}")

        return result

    return wrapper


# Timed decorator
def timed(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        start = time.time()

        result = func(*args, **kwargs)

        end = time.time()

        print(f"Execution time: {end - start:.4f} seconds")

        return result

    return wrapper


# Retry decorator
def retry(max_attempts):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for attempt in range(1, max_attempts + 1):

                try:
                    return func(*args, **kwargs)

                except ValueError as e:
                    print(f"Attempt {attempt} failed: {e}")

            print("All attempts failed")
            return None

        return wrapper

    return decorator


# Apply all three decorators
@logging_decorator
@timed
@retry(max_attempts=3)
def sample_function():

    print("Executing sample function")

    time.sleep(1)

    return "Task completed"


print(sample_function())