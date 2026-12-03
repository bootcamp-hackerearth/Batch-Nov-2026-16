import time

def logging_decorator(func):
    def wrapper():
        print(f"Calling {func.__name__}")
        result = func()
        print(f"Finished {func.__name__}")
        return result
    return wrapper

def timed(func):
    def wrapper():
        start = time.time()
        result = func()
        end = time.time()

        print(f"Execution time: {end - start:.4f} seconds")
        return result
    return wrapper


def retry(max_attempts):
    def decorator(func):
        def wrapper():
            for attempt in range(max_attempts):
                try:
                    return func()
                except Exception:
                    print(f"Attempt {attempt + 1} failed")

            print("All attempts failed")

        return wrapper

    return decorator


@logging_decorator
@timed
@retry(3)
def sample_task():
    print("Running sample task")
    return "Success"


result = sample_task()
print("Result:", result)