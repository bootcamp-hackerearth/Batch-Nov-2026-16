
# Global variable
count = 10

def global_example():
    global count
    count = 20
    print("Inside global function:", count)


def local_example():
    count = 5
    print("Inside local function:", count)


def nonlocal_example():
    value = 100

    def inner_function():
        nonlocal value
        value = 200
        print("Inside inner function:", value)

    inner_function()
    print("Inside outer function:", value)


print("Original global count:", count)

local_example()
print("After local function:", count)

global_example()
print("After global function:", count)

nonlocal_example()
