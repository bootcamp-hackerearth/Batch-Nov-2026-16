def logging_decorator(func):
    def wrapper():
        print(f"Calling {func.__name__}")
        result = func()
        print(f"Finished {func.__name__}")
        return result
    return wrapper

@logging_decorator
def greet():
    print("Hello!")
greet()