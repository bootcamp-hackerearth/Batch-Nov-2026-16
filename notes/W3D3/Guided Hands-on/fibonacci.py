from itertools import islice

def fibonacci():
    first, second = 0, 1

    while True:
        yield first
        first, second = second, first + second

for number in islice(fibonacci(), 10):
    print(number)