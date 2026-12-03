from collections import Counter

text = input("Enter a string: ")

character_count = Counter(text)

print("Character counts:")
for character, count in character_count.items():
    print(f"{character}: {count}")