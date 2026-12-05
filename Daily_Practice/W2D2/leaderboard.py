from collections import namedtuple

# Create a namedtuple
Student = namedtuple("Student", ["name", "score"])

# Store student records
students = [
    Student("Om", 85),
    Student("Rahul", 92),
    Student("Aman", 78),
    Student("Priya", 95),
    Student("Neha", 88)
]

# Sort students according to score
leaderboard = sorted(
    students,
    key=lambda student: student.score,
    reverse=True
)

# Display leaderboard
print("===== LEADERBOARD =====")

for student in leaderboard:
    print(student.name, ":", student.score)