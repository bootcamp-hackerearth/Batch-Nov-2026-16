x = 10  # Global variable
def outer():
    x = 20
    def inner():
        nonlocal x
        x = 30
        print("Nonlocal:", x)
    inner()
    print("Outer:", x)

def demo():
    x = 5  # Local variable
    print("Local:", x)

demo()
print("Global:", x)
outer()