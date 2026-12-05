def multiplier(n):

    def multiply(x):
        return x * n

    return multiply


# Create multiplier functions
double = multiplier(2)
triple = multiplier(3)
five_times = multiplier(5)

# Call the functions
print(double(10))
print(triple(10))
print(five_times(10))