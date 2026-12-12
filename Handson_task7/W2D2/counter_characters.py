
from collections import Counter

text = input("Enter a sentence: ")

# Count each character
character_count = Counter(text)

print("\nCharacter counts:")

for character, count in character_count.items():
    print(repr(character), ":", count)

# Display the most common 3 characters
print("\nTop 3 characters:")
print(character_count.most_common(3))
