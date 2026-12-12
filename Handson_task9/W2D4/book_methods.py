class Book:
    book_count = 0  # Class attribute

    def __init__(self, title, author):
        self.title = title
        self.author = author
        Book.book_count += 1

    # Class method
    @classmethod
    def get_book_count(cls):
        return cls.book_count

    # Static method
    @staticmethod
    def is_valid_price(price):
        return price > 0


# Create objects
book1 = Book("Python Basics", "John")
book2 = Book("Java Programming", "David")
book3 = Book("Flask Development", "Smith")

# Access class method
print("Total Books:", Book.get_book_count())

# Access static method
print("Is price 500 valid?", Book.is_valid_price(500))
print("Is price -100 valid?", Book.is_valid_price(-100))