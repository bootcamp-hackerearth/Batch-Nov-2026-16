import time


# Decorator to measure execution time
def timed(func):
    def wrapper():
        start = time.time()

        func()

        end = time.time()

        print("Execution time:", round(end - start, 2), "seconds")

    return wrapper


# Decorator to retry a function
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


@timed
def process_data():
    time.sleep(2)
    print("Data processing completed")


count = 0


@retry(max_attempts=3)
def connect_server():
    global count
    count += 1

    if count < 3:
        raise Exception("Server connection failed")

    print("Server connected successfully")


print("Testing timed decorator:")
process_data()

print("\nTesting retry decorator:")
connect_server()