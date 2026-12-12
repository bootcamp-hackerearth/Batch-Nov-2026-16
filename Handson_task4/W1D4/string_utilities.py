
# String Utilities

# 1. Palindrome Check
def check_palindrome(text):
    text = text.lower().replace(" ", "")
    
    if text == text[::-1]:
        print("Palindrome")
    else:
        print("Not a palindrome")


# 2. Word Count
def word_count(text):
    words = text.split()
    print("Total words:", len(words))


# 3. Title Case
def title_case(text):
    print("Title Case:", text.title())


# Main Program
text = input("Enter a string: ")

check_palindrome(text)
word_count(text)
title_case(text)
