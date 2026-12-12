S1-T07: Python Setup, Variables & Data Types

1. Python Setup

Python is a high-level programming language.

Install Python.

Install VS Code.

Install the Python extension in VS Code.

Check installation using python --version.

2. Variables

A variable stores data in a program.

Example:

ncr_id = "NCR001"
quantity = 10
severity = "critical"

3. Data Types

Data type

Example

int

10

float

25.5

str

"NCR001"

bool

True

list

[1, 2, 3]

tuple

(1, 2, 3)

dict

{"severity": "critical"}

set

{1, 2, 3}

4. type() Function

The type() function identifies the data type of a variable.

Example:

quantity = 10
print(type(quantity))

Output:

<class 'int'>

5. Application in MFG-CP-04

ncr_id stores the NCR identification number.

quantity stores the affected quantity.

severity stores the NCR severity.

repeat_flag stores whether the NCR is a repeat.

Python variables and data types help us store and process NCR and CAPA information.