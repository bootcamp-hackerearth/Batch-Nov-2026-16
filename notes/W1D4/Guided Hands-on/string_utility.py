text = input("Enter a string: ")

# Palindrome check
cleaned_text = text.lower().replace(" ", "")

if cleaned_text == cleaned_text[::-1]:
    print("Palindrome: Yes")
else:
    print("Palindrome: No")

# Word count
words = text.split()
print(f"Word count: {len(words)}")

# Title case
print(f"Title case: {text.title()}")