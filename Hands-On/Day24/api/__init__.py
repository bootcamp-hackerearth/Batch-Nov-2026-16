# ASSIGNMENT 3 - CORS TEST BEFORE FIX
#
# Browser Console:
# Access to fetch at 'http://127.0.0.1:5000/api/v1/trainees'
# from origin 'http://127.0.0.1:5500' has been blocked by CORS policy:
# No 'Access-Control-Allow-Origin' header is present on the requested resource.
#
# GET http://127.0.0.1:5000/api/v1/trainees net::ERR_FAILED 200 (OK)
# CORS test error: TypeError: Failed to fetch
#
# Result: API returned 200, but browser blocked access because
# the required CORS response header was missing.


from flask_cors import CORS


def init_cors(app):
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "http://127.0.0.1:5500"
                ]
            }
        }
    )


# ASSIGNMENT 3 - CORS TEST AFTER FIX
#
# Allowed origin:
# http://127.0.0.1:5500
#
# Reason:
# This origin serves our frontend HTML test page.
# It needs access to the Flask trainee API.
#
# Successful browser response:
# {
#   "data": [],
#   "message": "Trainees retrieved",
#   "page": 1,
#   "per_page": 10,
#   "status": "success",
#   "total": 0
# }
#
# Result: CORS error resolved successfully.