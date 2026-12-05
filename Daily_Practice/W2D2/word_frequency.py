from collections import Counter

# Open and read the text file
with open("sample.txt", "r") as file:
    text = file.read()

# Convert text into lowercase words
words = text.lower().split()

# Count word frequency
word_count = Counter(words)

# Print the top 10 most common words
print("Top 10 Most Frequent Words:")

for word, count in word_count.most_common(10):
    print(word, ":", count)