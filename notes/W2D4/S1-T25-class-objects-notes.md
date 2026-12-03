### Classes and Objects

- **Class:** A blueprint for creating objects.
- **Object:** An instance of a class.
- **Attribute:** A variable that stores object data.
- **Method:** A function defined inside a class.

### Creating a Class

```python
class Student:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def display(self):
        print(self.name, self.age)


student = Student("Arun", 21)
student.display()
```

### Important Terms

- `class`: Defines a class.
- `__init__()`: Initializes object attributes when an object is created.
- `self`: Refers to the current object.
- `self.name`: An instance attribute.
- `student = Student(...)`: Creates an object.

### Key Points

- Objects are created from classes.
- Each object can have its own attribute values.
- Methods define what an object can do.
- `self` is passed automatically when calling an instance method.
- Classes help keep related data and behaviour together.