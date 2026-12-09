
from flask import Blueprint

# Create batches Blueprint
batches_bp = Blueprint("batches", __name__)


# List all batches (GET)
@batches_bp.route("", methods=["GET"])
def list_batches():
    print("List batches route called")

    return {
        "message": "List batches route"
    }, 200


# Assignment Task 2 - Blueprint Independence Test

# Tested URL: /api/v1/batches
# Response: HTTP/1.1 200 OK
# Message: List batches route

# Verified that the trainees_bp before_request hook
# was NOT triggered when accessing the batches_bp route.
# This proves that the hook is scoped only to trainees_bp.