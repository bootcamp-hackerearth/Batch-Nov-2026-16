
from collections import namedtuple

# Create a Student record
Student = namedtuple("Student", ["student_id", "name", "department", "marks"])

# Create student records
student1 = Student(101, "Aravind", "ECE", 85)
student2 = Student(102, "Kumar", "CSE", 90)
student3 = Student(103, "Priya", "IT", 95)

students = [student1, student2, student3]

# Display student details
for student in students:
    print("\nStudent ID:", student.student_id)
    print("Name:", student.name)
    print("Department:", student.department)
    print("Marks:", student.marks)

# Find the student with highest marks
topper = max(students, key=lambda student: student.marks)

print("\nTopper:", topper.name)
print("Highest Marks:", topper.marks)
