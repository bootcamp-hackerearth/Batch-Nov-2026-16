
from api import create_app


# First configuration
class ConfigOne:
    APP_NAME = "Application One"
    TESTING = True


# Second configuration
class ConfigTwo:
    APP_NAME = "Application Two"
    TESTING = False


# Creating two independent Flask applications
app1 = create_app(ConfigOne)
app2 = create_app(ConfigTwo)


# Check their initial configurations
print("App 1:", app1.config["APP_NAME"])
print("App 2:", app2.config["APP_NAME"])

# Change configuration of only the first application
app1.config["APP_NAME"] = "Updated Application One"

# Check again
print("\nAfter updating App 1:")
print("App 1:", app1.config["APP_NAME"])
print("App 2:", app2.config["APP_NAME"])

# Prove that configurations are independent
assert app1.config is not app2.config
assert app1.config["APP_NAME"] != app2.config["APP_NAME"]

print("\nBoth Flask applications have independent configurations!")

# PROOF OF INDEPENDENT CONFIGURATIONS:
#
# App 1: Application One
# App 2: Application Two
#
# After updating App 1:
# App 1: Updated Application One
# App 2: Application Two
#
# Both Flask applications have independent configurations!
#
# Conclusion:
# Both applications were created using the same create_app()
# function, but changing the configuration of app1 did not
# affect app2.