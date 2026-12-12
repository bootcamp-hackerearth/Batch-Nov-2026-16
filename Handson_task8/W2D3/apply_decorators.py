import time


# 1. Closure
def multiplier(number):
    def calculate(value):
        return value * number

    return calculate


double = multiplier(2)


# 2. Logging decorator
def log_function(func):
    def wrapper():
        print("Function execution started")
        func()
        print("Function execution completed")

    return wrapper


# 3. Timed decorator
def timed(func):
    def wrapper():
        start = time.time()

        func()

        end = time.time()
        print("Execution time:", round(end - start, 2), "seconds")

    return wrapper


# 4. Retry decorator
def retry(max_attempts):
    def decorator(func):
        def wrapper():
            for attempt in range(1, max_attempts + 1):
                try:
                    print("Attempt:", attempt)
                    func()
                    return
                except Exception as error:
                    print("Error:", error)

            print("All attempts failed")

        return wrapper

    return decorator


count = 0


# Applying all three decorators
@log_function
@timed
@retry(max_attempts=3)
def process_student():
    global count
    count += 1

    if count < 2:
        raise Exception("Temporary processing error")

    result = double(50)
    print("Student processing completed")
    print("Double of 50:", result)


# Execute the function
process_student()