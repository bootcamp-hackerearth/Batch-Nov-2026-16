
FISHBONE_CATEGORIES = [
    "man",
    "machine",
    "method",
    "material",
    "measurement",
    "environment"
]


def validate_rca(data):

    method = data.get("method")

    # Check the selected RCA method
    if method == "5_whys":

        why_chain = data.get("why_chain", [])

        # Five Why questions and five answers are required
        if len(why_chain) != 10:
            raise ValueError("5 Whys must contain five question-answer pairs")

        for entry in why_chain:
            if not isinstance(entry, str) or not entry.strip():
                raise ValueError("Every Why entry must contain text")

    elif method == "fishbone":

        fishbone = data.get("fishbone", {})

        # Check all six fishbone categories
        for category in FISHBONE_CATEGORIES:

            causes = fishbone.get(category, [])

            if not causes:
                raise ValueError(
                    f"At least one cause is required for {category}"
                )

            for cause in causes:
                if not isinstance(cause, str) or not cause.strip():
                    raise ValueError("Every cause must contain text")

    else:
        raise ValueError("Invalid RCA method")

    return True
