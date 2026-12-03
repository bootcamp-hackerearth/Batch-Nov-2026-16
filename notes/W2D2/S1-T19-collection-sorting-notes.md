## Collections Module

The `collections` module provides specialised data structures.

- `Counter`: Counts element occurrences.
- `defaultdict`: Provides default values for missing dictionary keys.
- `deque`: Allows adding and removing elements from both ends.
- `namedtuple`: Creates tuples with named fields.

```python
from collections import Counter, defaultdict, deque, namedtuple

# Counter
counts = Counter(["apple", "banana", "apple"])

# defaultdict
groups = defaultdict(list)
groups["A"].append("Alice")

# deque
queue = deque([1, 2, 3])
queue.appendleft(0)

# namedtuple
Student = namedtuple("Student", ["name", "age"])
student = Student("Arun", 21)
```

## Sorting

**sorted()**
- Returns a new sorted list.
- Does not modify the original collection.

```python
numbers = [5, 2, 8, 1]
result = sorted(numbers)
```

**sort()**
- Sorts a list in place.
- Modifies the original list.
- Returns `None`.

```python
numbers.sort()
```

**Sorting options**
- `reverse=True`: Sorts in descending order.
- `key`: Specifies the sorting criteria.
- `lambda`: Commonly used with `key` to define sorting criteria.

```python
students = [
    {"name": "Arun", "marks": 85},
    {"name": "Meera", "marks": 92}
]

result = sorted(students, key=lambda student: student["marks"])
```