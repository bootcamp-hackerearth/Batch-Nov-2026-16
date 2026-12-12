
students = [
    {"name": "Aravind", "department": "ECE", "marks": 85},
    {"name": "Kumar", "department": "CSE", "marks": 90},
    {"name": "Priya", "department": "IT", "marks": 95},
    {"name": "Ravi", "department": "ECE", "marks": 75},
    {"name": "Divya", "department": "IT", "marks": 88}
]

# Sort by marks in ascending order
ascending = sorted(students, key=lambda student: student["marks"])

print("Ascending Order:")
for student in ascending:
    print(student["name"], "-", student["marks"])

# Sort by marks in descending order
descending = sorted(
    students,
    key=lambda student: student["marks"],
    reverse=True
)

print("\nDescending Order:")
for student in descending:
    print(student["name"], "-", student["marks"])
