# Python OOP Assignment – BankAccount and Shapes

## 1. BankAccount – Read-only Property
- Converted the balance attribute into a read-only property using `@property`.
- Used `_balance` to store the account balance internally.
- Allowed users to check the balance but prevented direct modification.
- Updated the balance only through deposit and withdraw methods.
- Used `ValueError` to handle invalid amounts and insufficient funds.

## 2. Abstract Shape Class
- Created an abstract `Shape` class using `ABC`.
- Used `@abstractmethod` to define the `area()` method.
- Created three child classes: `Circle`, `Rectangle` and `Triangle`.
- Implemented the `area()` method separately in each child class.
- Used inheritance to reuse the common structure of the Shape class.
- Used the `math` module to calculate the area of a circle.