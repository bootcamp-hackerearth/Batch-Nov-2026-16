
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://localhost/ncr"
)

# Containment deadlines (hours)
CRITICAL_CONTAINMENT_HOURS = int(
    os.getenv("CRITICAL_CONTAINMENT_HOURS", 24)
)

MAJOR_CONTAINMENT_HOURS = int(
    os.getenv("MAJOR_CONTAINMENT_HOURS", 72)
)

# CAPA deadlines (days)
CORRECTIVE_DUE_DAYS = int(
    os.getenv("CORRECTIVE_DUE_DAYS", 30)
)

PREVENTIVE_DUE_DAYS = int(
    os.getenv("PREVENTIVE_DUE_DAYS", 60)
)

# Effectiveness verification (days)
EFFECTIVENESS_DAYS = int(
    os.getenv("EFFECTIVENESS_DAYS", 90)
)

# Repeat detection window (days)
REPEAT_WINDOW_DAYS = int(
    os.getenv("REPEAT_WINDOW_DAYS", 180)
)
