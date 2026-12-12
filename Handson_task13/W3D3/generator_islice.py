from itertools import islice


def squares():
    number = 1
    while True:
        yield number * number
        number += 1


for value in islice(squares(), 5):
    print(value)