from collections import Counter

with open("sample.txt", "r") as file:
    text = file.read().lower()

words = text.split()

word_count = Counter(words)

print("Top 10 words:")

for word, count in word_count.most_common(10):
    print(f"{word}: {count}")