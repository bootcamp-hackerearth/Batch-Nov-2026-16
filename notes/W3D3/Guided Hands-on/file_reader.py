def read_file(file_path):
    with open(file_path, "r") as file:
        for line in file:
            yield line.strip()

for line in read_file("sample.txt"):
    print(line)