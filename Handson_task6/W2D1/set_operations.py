
# Set Operations on Student IDs

class_a = [101, 102, 103, 104, 105]
class_b = [104, 105, 106, 107, 108]

set_a = set(class_a)
set_b = set(class_b)

# 1. Students in either class
print("All student IDs:", set_a.union(set_b))

# 2. Students in both classes
print("Common student IDs:", set_a.intersection(set_b))

# 3. Students only in Class A
print("Only in Class A:", set_a.difference(set_b))

# 4. Students only in Class B
print("Only in Class B:", set_b.difference(set_a))

# 5. Students in either class but not both
print("Unique student IDs:", set_a.symmetric_difference(set_b))
