### 1. Inheritance
- Inheritance allows a child class to reuse attributes and methods from a parent class.
- It helps avoid writing the same code again.
- A child class can also have its own attributes and methods.

### 2. Method Overriding
- Method overriding happens when a child class defines a method that already exists in its parent class.
- The child class provides its own implementation of that method.
- When called through the child object, the overridden method is executed.

### 3. `super()`
- `super()` is used to access methods from the parent class.
- It is commonly used to call the parent's `__init__()` method.

### Example

```python
class Animal:
    def speak(self):
        print("Animal makes a sound")

class Dog(Animal):
    def speak(self):
        print("Dog barks")

dog = Dog()
dog.speak()
```

**Output:**
```text
Dog barks
```
Here, `Dog` inherits from `Animal` and overrides its `speak()` method.