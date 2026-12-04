
# Task 2.1: Reading lines using a generator

# def read_lines(path):
#     with open(path, "r") as file:
#         for line in file:
#             line = line.strip()

#             if line:
#                 yield line

# Counter to track how many lines are read
lines_read = 0

def read_lines(path):
    global lines_read

    with open(path, "r") as file:
        for line in file:
            lines_read += 1
            print("Reading line:", lines_read)

            line = line.strip()

            if line:
                yield line


# Task 2.1: Parsing lines into name and score tuples

def parse(lines):
    for line in lines:
        name, score = line.split(":")
        yield (name, int(score))



# Task 2.1: Filtering top scorers using a generator expression

def top_scorers(records, mark=75):
    return ((name, score) for name, score in records if score >= mark)

records = parse(read_lines("students.txt"))

top_students = top_scorers(records)

for student in top_students:
    print(student)


# Task 2.2: Generate a file with 1000 student records

with open("students_1000.txt", "w") as file:
    for i in range(1, 1001):
        file.write(f"Student{i}:{i % 101}\n")



# Create the lazy pipeline

records = parse(read_lines("students_1000.txt"))

top_students = top_scorers(records, mark=75)

# Consume only the first 5 results
first_five = []

for student in top_students:
    first_five.append(student)

    if len(first_five) == 5:
        break

print("\nFirst 5 top scorers:")
print(first_five)

print("\nLines read before 5 results:", lines_read)



# Task 2.3: Flatten multiple iterables using yield from

def flatten(*iterables):
    for iterable in iterables:
        yield from iterable



# Testing flatten()

list1 = [1, 2, 3]
list2 = [4, 5, 6]
list3 = [7, 8, 9]

result = flatten(list1, list2, list3)

print(list(result))
