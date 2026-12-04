from gradebook.parsing import load_file


records = load_file("trainees.txt")

print("\nValid Trainee Records:")

for trainee in records:
    print(trainee)