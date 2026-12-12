
def multiplier(number):
    def calculate(value):
        return value * number

    return calculate


# Create multiplier functions
double = multiplier(2)
triple = multiplier(3)
five_times = multiplier(5)

# Test the functions
print("Double of 10:", double(10))
print("Triple of 10:", triple(10))
print("Five times 10:", five_times(10))
