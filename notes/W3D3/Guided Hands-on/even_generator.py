def even_numbers(limit):
    for number in range(0, limit + 1, 2):
        yield number

for number in even_numbers(20):
    print(number)