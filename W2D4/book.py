class Book:

    # Class attribute
    book_count = 0

    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year

        Book.book_count += 1

    # Class method
    @classmethod
    def from_string(cls, book_string):

        title, author, year = book_string.split(",")

        return cls(title, author, int(year))

    # Static method
    @staticmethod
    def validate_year(year):

        return year > 0 and year <= 2026


# Creating objects
book1 = Book("Python Basics", "John", 2022)
book2 = Book("Learn Django", "Alex", 2023)

# Creating object using classmethod
book3 = Book.from_string("Java Basics,David,2021")

print(book1.title)
print(book3.title)

# Class attribute
print("Total books:", Book.book_count)

# Static method
print(Book.validate_year(2022))
print(Book.validate_year(-2020))