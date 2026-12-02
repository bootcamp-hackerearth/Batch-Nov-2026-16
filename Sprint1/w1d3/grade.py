# Grader

marks = float(input("Enter your marks: "))

if marks < 0 or marks > 100:
    print("Invalid marks. Please enter marks between 0 and 100.")

elif marks >= 90:
    grade = "A"
    print("Grade:", grade)

elif marks >= 80:
    grade = "B"
    print("Grade:", grade)

elif marks >= 70:
    grade = "C"
    print("Grade:", grade)

elif marks >= 60:
    grade = "D"
    print("Grade:", grade)

else:
    grade = "F"
    print("Grade:", grade)