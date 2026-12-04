from pathlib import Path
from datetime import datetime, date, timedelta
import json

from gradebook import parse_line, grade


# Create data folder
data_dir = Path("data")
data_dir.mkdir(exist_ok=True)

# Create scores.txt
scores_file = data_dir / "scores.txt"

scores_file.write_text(
    "Om:85\n"
    "Rahul:92\n"
    "Priya:75\n"
    "Aman:55\n"
    "Sneha:65\n"
)
lines = scores_file.read_text().splitlines()
# Parse each line using gradebook
records = []

for line in lines:
    name, score = parse_line(line)

    student = {
        "name": name,
        "score": score,
        "grade": grade(score)
    }

    records.append(student)

# Get current date and time
now = datetime.now()

# Convert datetime into ISO 8601 format
generated = now.isoformat(timespec="seconds")

print(generated)

# Create payload dictionary
payload = {
    "generated": generated,
    "count": len(records),
    "records": records
}

print(payload)

# Create results.json file
results_file = data_dir/ "results.json"

# Write payload into JSON file
with results_file.open("w") as file:
    json.dump(payload, file, indent=2)

# Read results.json
with results_file.open("r") as file:
    parsed = json.load(file)

print(parsed)

# Verify the round trip
assert parsed["count"] == len(parsed["records"])

# Format generated timestamp for humans
generated_time = datetime.strptime(
    parsed["generated"],
    "%Y-%m-%dT%H:%M:%S"
)

human_time = generated_time.strftime("%d %b %Y, %H:%M")

print("Generated:", human_time)

# Task 2: Date arithmetic

def days_until(deadline_iso: str) -> int:
    deadline = date.fromisoformat(deadline_iso)
    today = date.today()

    difference = deadline - today

    return difference.days

# Test for a date next month
print("Days until deadline:", days_until("2027-01-15"))

# Task 2: Handle bad JSON

bad_json = '{"name": "Om", "score": 85'

try:
    json.loads(bad_json)

except json.JSONDecodeError as error:
    print("Invalid JSON detected!")
    print("Error:", error)
    print("Error position:", error.pos)
    print("Line number:", error.lineno)
    print("Column number:", error.colno)