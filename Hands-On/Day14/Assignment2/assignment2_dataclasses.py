
from dataclasses import dataclass, field
class ScoreRangeError(Exception):
    def __init__(self, value):
        self.value = value
        super().__init__(f"Score {value} is out of range")

@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self):
        if self.score < 0 or self.score > 100:
            raise ScoreRangeError(self.score)

        if self.score >= 90:
            self.grade = "A"
        elif self.score >= 80:
            self.grade = "B"
        elif self.score >= 70:
            self.grade = "C"
        elif self.score >= 60:
            self.grade = "D"
        else:
            self.grade = "F"


def find(roster: list[TraineeRecord], name: str) -> TraineeRecord | None:
    for trainee in roster:
        if trainee.name == name:
            return trainee

    return None            

def best_by_tag(roster: list[TraineeRecord], tag: str) -> TraineeRecord | None:
    matching = [
        trainee for trainee in roster
        if tag in trainee.tags
    ]

    if not matching:
        return None

    return max(matching, key=lambda trainee: trainee.score)

def load_score(raw: str) -> int | str:
    try:
        return int(raw)
    except ValueError:
        return "Invalid score"

@dataclass(order=True)
class Ranked:
    score: int
    name: str

@dataclass(frozen=True)
class Slot:
    day: str
    hour: int

alice = TraineeRecord("Alice", 92)
bob = TraineeRecord("Bob", 85)

alice2 = TraineeRecord("Alice", 92)

# Demonstrating repr
print(repr(alice))

# Demonstrating value equality
print(alice == alice2)
print(alice == bob)

print(alice)
print(bob)

# # Testing invalid score
# charlie = TraineeRecord("Charlie", 120)

roster = [
    Ranked(75, "Alice"),
    Ranked(95, "Bob"),
    Ranked(85, "Charlie"),
    Ranked(60, "David")
]

roster.sort()

print(roster)

slot1 = Slot("Monday", 10)

print(slot1)

schedule = {
    slot1: "Python Class"
}

print(schedule)
print(schedule[slot1])


trainee_roster = [
    TraineeRecord("Alice", 92, ["Python", "SQL"]),
    TraineeRecord("Bob", 85, ["Python"]),
    TraineeRecord("Charlie", 78, ["Java"])
]

result = find(trainee_roster, "Alice")
print(result)

best = best_by_tag(trainee_roster, "Python")
print(best)

# Calling functions without None checks

# result = find(trainee_roster, "Alice")
# print(result.name)

# best = best_by_tag(trainee_roster, "Python")
# print(best.score)

# Calling functions with None checks

result = find(trainee_roster, "Alice")

if result is not None:
    print(result.name)
else:
    print("Trainee not found")


best = best_by_tag(trainee_roster, "Python")

if best is not None:
    print(best.score)
else:
    print("No trainee found with this tag")


score = load_score("95")

if isinstance(score, int):
    print("Valid score:", score)
else:
    print("Error:", score)    