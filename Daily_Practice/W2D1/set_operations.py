students_a = [101, 102, 103, 104, 105]

students_b = [104, 105, 106, 107, 108]

# Convert lists into sets
set_a = set(students_a)
set_b = set(students_b)

# Union - All student IDs from both sets
print("Union:", set_a.union(set_b))

# Intersection - Common student IDs
print("Intersection:", set_a.intersection(set_b))

# Difference - IDs present in A but not in B
print("Difference:", set_a.difference(set_b))

# Symmetric Difference - IDs present in either set but not both
print("Symmetric Difference:", set_a.symmetric_difference(set_b))