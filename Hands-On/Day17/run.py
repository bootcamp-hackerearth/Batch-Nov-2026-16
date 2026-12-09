from flask import url_for
from api import create_app

app = create_app()

# Generate trainee URL using Blueprint endpoint
with app.test_request_context():
    print(url_for("trainees.get_trainee", trainee_id=7))


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])


# Assignment 4 - url_for() Output Comparison

# v1 url_prefix = "/api/v1/trainees"
# Output: /api/v1/trainees/7

# v2 url_prefix = "/api/v2/trainees"
# Output: /api/v2/trainees/7

# Result:
# Changing the Blueprint's url_prefix automatically changes
# the generated URL without modifying individual route paths.
