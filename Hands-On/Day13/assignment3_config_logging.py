
import re
import os
from dotenv import load_dotenv
import logging

# Compile regex pattern for validating IDs
ID_PATTERN = re.compile(r"^T-\d{4}$")

ID_SEARCH_PATTERN = re.compile(r"T-(\d{4})")


def is_valid_id(tid: str) -> bool:
    return bool(ID_PATTERN.fullmatch(tid))

def extract_ids(text: str) -> list[str]:
    return ["T-" + match for match in ID_SEARCH_PATTERN.findall(text)]


def redact(text: str) -> str:
    return ID_SEARCH_PATTERN.sub("T-****", text)


sample_text = "T-1041 passed and T-2210 failed"

print(extract_ids(sample_text))
print(redact("T-1041 passed, T-2210 failed"))

print(is_valid_id("T-1041"))
print(is_valid_id("T-9"))
print(is_valid_id("XT-1041"))
print(is_valid_id("T-10411"))

# .env is ignored by Git through the .gitignore file in the project root.
load_dotenv()

DATA_DIR = os.getenv("DATA_DIR", "./data")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Create a logger
logger = logging.getLogger("assignment3")

# Set logging level from .env
logger.setLevel(LOG_LEVEL.upper())

# Create console handler
console_handler = logging.StreamHandler()

# Console should display INFO and above
console_handler.setLevel(logging.INFO)

# Create file handler
file_handler = logging.FileHandler("run.log")

# File should record DEBUG and above
file_handler.setLevel(logging.DEBUG)

# Create a shared formatter
formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)
# Apply the same formatter to both handlers
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# Attach handlers to the logger
logger.addHandler(console_handler)
logger.addHandler(file_handler)

# Emit messages at all five logging levels
logger.debug("This is a DEBUG message")
logger.info("This is an INFO message")
logger.warning("This is a WARNING message")
logger.error("This is an ERROR message")
logger.critical("This is a CRITICAL message")


# Test parsing failure and log the full traceback
try:
    value = int("hello")
except ValueError:
    logger.exception("Parsing failed while converting text to integer")

print("Program continued after handling the error")


print("DATA_DIR:", DATA_DIR)
print("LOG_LEVEL:", LOG_LEVEL)

# Console output when LOG_LEVEL=INFO:
# 2026-12-01 22:38:03,664 - INFO - assignment3 - This is an INFO message
# 2026-12-01 22:38:03,664 - WARNING - assignment3 - This is a WARNING message
# 2026-12-01 22:38:03,664 - ERROR - assignment3 - This is an ERROR message
# 2026-12-01 22:38:03,665 - CRITICAL - assignment3 - This is a CRITICAL message

# Console output when LOG_LEVEL=DEBUG:
# 2026-12-01 22:40:28,192 - INFO - assignment3 - This is an INFO message
# 2026-12-01 22:40:28,192 - WARNING - assignment3 - This is a WARNING message
# 2026-12-01 22:40:28,192 - ERROR - assignment3 - This is an ERROR message
# 2026-12-01 22:40:28,192 - CRITICAL - assignment3 - This is a CRITICAL message

# Confirmed: run.log contains the full ValueError traceback,
# including the file name and line number.
# The program continued after handling the exception.