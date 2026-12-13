import os
from urllib.parse import unquote, urlsplit
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

CRITICAL_CONTAINMENT_HOURS = 24
MAJOR_CONTAINMENT_HOURS = 72
CORRECTIVE_DUE_DAYS = 30
PREVENTIVE_DUE_DAYS = 60
EFFECTIVENESS_DAYS = 90
REPEAT_WINDOW_DAYS = 180

def connect_db(database_url):
    if not database_url:
        raise RuntimeError("Set DATABASE_URL to the MySQL database URL.")

    url = urlsplit(database_url)
    return mysql.connector.connect(
        host=url.hostname or "localhost",
        port=url.port or 3306,
        user=unquote(url.username or ""),
        password=unquote(url.password or ""),
        database=unquote(url.path.lstrip("/")),
    )