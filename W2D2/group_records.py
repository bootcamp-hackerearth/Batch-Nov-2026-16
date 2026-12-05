from collections import defaultdict

students = [
    ("Om", "Python"),
    ("Rahul", "Java"),
    ("Aman", "Python"),
    ("Priya", "Java"),
    ("Neha", "Python")
]

groups = defaultdict(list)

for name, course in students:
    groups[course].append(name)

print(dict(groups))