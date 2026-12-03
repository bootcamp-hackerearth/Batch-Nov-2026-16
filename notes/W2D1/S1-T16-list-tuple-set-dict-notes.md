## Lists

A list is an ordered, mutable collection that allows duplicate values. List is mutable.

- Created using `[]`.
- Supports indexing and slicing.
- Elements can be added, modified and removed.

Common methods:
- `append()`: Adds an element.
- `extend()`: Adds multiple elements.
- `insert()`: Adds an element at a specific position.
- `remove()`: Removes a specific element.
- `pop()`: Removes and returns an element.
- `sort()`: Sorts the list.
- `reverse()`: Reverses the list.

## Tuples

A tuple is an ordered, immutable collection that allows duplicate values. Tuple is immutable.

- Created using `()`.
- Supports indexing and slicing.
- Elements cannot be modified after creation.
- `count()`: Counts occurrences.
- `index()`: Returns the position of an element.

## Sets

A set is an unordered collection of unique elements. Sets are mutable.

- Created using `{}` or `set()`.
- Does not allow duplicate values.
- Does not support indexing.
- Useful for removing duplicates and set operations.

Common methods:
- `add()`: Adds an element.
- `update()`: Adds multiple elements.
- `remove()`: Removes an element (raises an error if missing).
- `discard()`: Removes an element without raising an error if missing.
- `pop()`: Removes and returns an arbitrary element.

Set operations:
- Union (`|`): Combines two sets.
- Intersection (`&`): Returns common elements.
- Difference (`-`): Returns elements present only in the first set.
- Symmetric difference (`^`): Returns elements present in either set, but not both.

## Dictionaries

A dictionary is a mutable collection of key-value pairs. Dictionaries are mutable.

- Created using `{}`.
- Keys must be unique and hashable.
- Values can be of any data type.
- Access values using their keys.

Common methods:
- `get()`: Returns a value for a key.
- `keys()`: Returns all keys.
- `values()`: Returns all values.
- `items()`: Returns key-value pairs.
- `update()`: Adds or updates entries.
- `pop()`: Removes an entry using its key.
- `popitem()`: Removes and returns the last inserted pair.