
# List Operations

students = ["Aravind", "Kumar", "Ravi"]

# 1. Append
students.append("Priya")
print("After append:", students)

# 2. Insert
students.insert(1, "Manoj")
print("After insert:", students)

# 3. Remove
students.remove("Kumar")
print("After remove:", students)

# 4. Pop
removed_student = students.pop()
print("Removed student:", removed_student)
print("After pop:", students)

# 5. Sort
numbers = [40, 10, 30, 20]
numbers.sort()
print("Sorted numbers:", numbers)


# Copy vs Reference

original = [10, 20, 30]

# Reference
reference = original
reference.append(40)

print("\nOriginal after reference change:", original)
print("Reference:", reference)

# Independent copy
copy_list = original.copy()
copy_list.append(50)

print("\nOriginal after copy change:", original)
print("Copy:", copy_list)
