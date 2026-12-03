### 1. OOP Pillars

OOP has four main pillars:

**Encapsulation**
- Keeps data and methods together inside a class.
- Controls access to an object's data.

**Inheritance**
- Allows one class to reuse properties and methods of another class.
- The child class inherits from the parent class.

**Polymorphism**
- Allows different classes to use the same method name with different behaviour.

**Abstraction**
- Hides implementation details and exposes only essential functionality.

### 2. Modules

A module is a Python file containing reusable code such as functions, classes and variables.

- `import`: Imports a module.
- `from ... import`: Imports specific items.
- `as`: Gives an imported module an alias.
- `__name__ == "__main__"`: Checks whether a file is being run directly.

Example:

```python
import math

print(math.sqrt(25))
```

### 3. Virtual Environments

A virtual environment creates an isolated Python environment for a project.

- Keeps project dependencies separate.
- Prevents package conflicts between projects.
- Allows each project to have its own installed packages.

**Create a virtual environment:**

```bash
python3 -m venv .venv
```

**Activate on macOS/Linux:**

```bash
source .venv/bin/activate
```

**Install a package:**

```bash
python -m pip install requests
```

**Save dependencies:**

```bash
pip freeze > requirements.txt
```

**Install dependencies:**

```bash
pip install -r requirements.txt
```

**Deactivate:**

```bash
deactivate
```