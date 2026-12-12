
# S1-T14: 10 Comprehension Exercises

# 1. Create squares from 1 to 10
squares = [x ** 2 for x in range(1, 11)]
print("1. Squares:", squares)

# 2. Create even numbers from 1 to 20
even_numbers = [x for x in range(1, 21) if x % 2 == 0]
print("2. Even numbers:", even_numbers)

# 3. Create odd numbers from 1 to 20
odd_numbers = [x for x in range(1, 21) if x % 2 != 0]
print("3. Odd numbers:", odd_numbers)

# 4. Convert names to uppercase
names = ["aravind", "rahul", "kumar"]
uppercase_names = [name.upper() for name in names]
print("4. Uppercase names:", uppercase_names)

# 5. Filter words with more than 4 characters
words = ["apple", "cat", "banana", "dog", "orange"]
long_words = [word for word in words if len(word) > 4]
print("5. Long words:", long_words)

# 6. Create a dictionary of numbers and squares
square_dict = {x: x ** 2 for x in range(1, 6)}
print("6. Square dictionary:", square_dict)

# 7. Create a dictionary of names and their lengths
name_lengths = {name: len(name) for name in names}
print("7. Name lengths:", name_lengths)

# 8. Extract unique numbers using set comprehension
numbers = [1, 2, 2, 3, 4, 4, 5, 5]
unique_numbers = {x for x in numbers}
print("8. Unique numbers:", unique_numbers)

# 9. Filter marks greater than or equal to 50
marks = [35, 80, 45, 90, 60, 25]
passed_marks = [mark for mark in marks if mark >= 50]
print("9. Passed marks:", passed_marks)

# 10. Create a list of words with their lengths
word_lengths = [(word, len(word)) for word in words]
print("10. Word lengths:", word_lengths)
