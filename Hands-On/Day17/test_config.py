
import os
from api import create_app


# 1. Development configuration
dev_app = create_app("config.DevelopmentConfig")

print("Development:")
print("DEBUG:", dev_app.config["DEBUG"])
print("SECRET_KEY:", dev_app.config["SECRET_KEY"])


# 2. Testing configuration
test_app = create_app("config.TestConfig")

print("\nTesting:")
print("TESTING:", test_app.config["TESTING"])
print("DATABASE_URL:", test_app.config["DATABASE_URL"])


# 3. Production configuration
prod_app = create_app("config.ProductionConfig")

print("\nProduction:")
print("DEBUG:", prod_app.config["DEBUG"])
print("DATABASE_URL:", prod_app.config["DATABASE_URL"])


# 4. Prove production fails when DATABASE_URL is missing
os.environ.pop("DATABASE_URL", None)

try:
    create_app("config.ProductionConfig")
except KeyError as e:
    print("\nProduction correctly failed:", e)


# .gitignore contains: .env
