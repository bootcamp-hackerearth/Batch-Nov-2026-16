def log_function(func):
    def wrapper():
        print("Function execution started")

        func()

        print("Function execution completed")

    return wrapper


@log_function
def display_student():
    print("Student details displayed")


@log_function
def display_marks():
    print("Student marks displayed")


display_student()
print()
display_marks()