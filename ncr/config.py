
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://localhost/ncr"
)

# Containment time limits
CRITICAL_CONTAINMENT_HOURS = int(
    os.getenv("CRITICAL_CONTAINMENT_HOURS", 24)
)

MAJOR_CONTAINMENT_HOURS = int(
    os.getenv("MAJOR_CONTAINMENT_HOURS", 72)
)

# Action due dates
CORRECTIVE_DUE_DAYS = int(
    os.getenv("CORRECTIVE_DUE_DAYS", 30)
)

PREVENTIVE_DUE_DAYS = int(
    os.getenv("PREVENTIVE_DUE_DAYS", 60)
)

# Effectiveness and repeat issue tracking
EFFECTIVENESS_DAYS = int(
    os.getenv("EFFECTIVENESS_DAYS", 90)
)

REPEAT_WINDOW_DAYS = int(
    os.getenv("REPEAT_WINDOW_DAYS", 180)
)
