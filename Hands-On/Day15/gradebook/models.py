
from dataclasses import dataclass, field
from gradebook.errors import ScoreRangeError


@dataclass
class TraineeRecord:
    name: str
    score: float
    grade: str = field(init=False)
    tags: list = field(default_factory=list)

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("Name cannot be empty")

        if not 0 <= self.score <= 100:
            raise ScoreRangeError(
                f"score must be 0-100, got {self.score:g}",
                payload=self.score
            )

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

    def to_dict(self):
        return {
            "name": self.name,
            "score": self.score,
            "grade": self.grade,
            "tags": self.tags
        }

    @classmethod
    def from_dict(cls, data):
        trainee = cls(
            name=data["name"],
            score=data["score"],
            tags=data.get("tags", [])
        )
        return trainee
