from collections import defaultdict

students = [
    ("Arun", "Python"),
    ("Meera", "Java"),
    ("John", "Python"),
    ("Anu", "Java"),
    ("Rahul", "Python")
]

groups = defaultdict(list)

for name, course in students:
    groups[course].append(name)

for course, names in groups.items():
    print(f"{course}: {names}")