
from collections import defaultdict

# Student records
students = [
    ("Aravind", "ECE"),
    ("Kumar", "CSE"),
    ("Ravi", "ECE"),
    ("Priya", "IT"),
    ("Manoj", "CSE"),
    ("Divya", "IT")
]

# Group students by department
department_groups = defaultdict(list)

for name, department in students:
    department_groups[department].append(name)

# Display grouped records
for department, names in department_groups.items():
    print(department, ":", names)
