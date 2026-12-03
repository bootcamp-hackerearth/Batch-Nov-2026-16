students_a = [101, 102, 103, 104, 105]
students_b = [104, 105, 106, 107, 108]

set_a = set(students_a)
set_b = set(students_b)

print("Students in both lists:", set_a & set_b)
print("All unique students:", set_a | set_b)
print("Only in A:", set_a - set_b)
print("Only in B:", set_b - set_a)
print("In either list, but not both:", set_a ^ set_b)