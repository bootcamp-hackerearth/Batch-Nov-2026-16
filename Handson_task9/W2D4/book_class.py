class Book:
    def __init__(self, title, author, price):
        self.title = title
        self.author = author
        self.price = price

    def display_details(self):
        print("Book Title:", self.title)
        print("Author:", self.author)
        print("Price:", self.price)


# Create objects
book1 = Book("Python Basics", "John", 450)
book2 = Book("Java Programming", "David", 550)
book3 = Book("Flask Development", "Smith", 600)

# Display details
book1.display_details()
print()

book2.display_details()
print()

book3.display_details()