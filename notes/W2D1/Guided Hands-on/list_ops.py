# List operations
numbers = [10, 20, 30, 40]

numbers.append(50)
numbers.insert(1, 15)
numbers.remove(30)
removed = numbers.pop()

print("List:", numbers)
print("Removed:", removed)
print("First element:", numbers[0])
print("Slice:", numbers[1:3])

# Reference demonstration
original = [1, 2, 3]
reference = original

reference.append(4)

print("\nReference demo:")
print("Original:", original)
print("Reference:", reference)

# Copy demonstration
original = [1, 2, 3]
copied = original.copy()

copied.append(4)

print("\nCopy demo:")
print("Original:", original)
print("Copied:", copied)