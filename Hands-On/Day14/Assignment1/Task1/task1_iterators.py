
# Task 1.1: Using iter() and next() manually

shopping_items = ["Laptop", "Mouse", "Keyboard"]

# Convert the list into an iterator
it = iter(shopping_items)

try:
    print(next(it))
    print(next(it))
    print(next(it))
    print(next(it))

except StopIteration:
    print("StopIteration caught!")

# A for loop internally uses iter() and next().
# It automatically catches StopIteration when the iterator is exhausted.


# Task 1.2: Demonstrating iterator exhaustion

numbers = [10, 20, 30, 40]

# Create one iterator
it = iter(numbers)

# First time: consumes all elements
print(list(it))

# Second time: iterator is already exhausted
print(list(it))

# The original list survives because the iterator
# does not delete elements from the original list.
print(numbers)



# Task 1.3: Making our own class iterable

class Roster:

    def __init__(self, students):
        self.students = students

    # This method makes our class iterable
    def __iter__(self):
        return iter(self.students)


# Create an object of Roster class
my_roster = Roster(["Om", "Rahul", "Aman", "Priya"])


# 1. Using for loop
print("\nUsing for loop:")

for student in my_roster:
    print(student)


# 2. Using list()
print("\nUsing list():")
print(list(my_roster))


# 3. Using unpacking
print("\nUsing unpacking:")

a, b, c, d = my_roster
print(a, b, c, d)
