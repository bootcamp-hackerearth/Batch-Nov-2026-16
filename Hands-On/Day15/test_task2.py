
from gradebook.models import TraineeRecord
from gradebook.reports import list_records, summarise
from gradebook.storage import save, load
from gradebook.services import fetch


# Creating trainee records
records = [
    TraineeRecord("Rahul", 95),
    TraineeRecord("Priya", 85),
    TraineeRecord("Amit", 72),
    TraineeRecord("Neha", 55),
    TraineeRecord("Rohit", 80)
]


# Testing list_records()
print("\nSorted Records:")

sorted_records = list_records(records)

for trainee in sorted_records:
    print(trainee)


# Testing passing_only
print("\nPassing Records:")

passing_records = list_records(records, passing_only=True)

for trainee in passing_records:
    print(trainee)


# Testing summarise()
print("\nSummary:")

summary = summarise(records)
print(summary)


# Testing save()
save(records, "trainees.json")

print("\nRecords saved successfully!")


# Testing load()
loaded_records = load("trainees.json")

print("\nLoaded Records:")

for trainee in loaded_records:
    print(trainee)


# Testing fetch()
print("\nFetching API data:")

result = fetch(1)

print(result)
