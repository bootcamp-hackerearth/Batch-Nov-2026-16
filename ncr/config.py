import os
from dotenv import load_dotenv
import mysql.connector
from sqlalchemy import URL

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
TEST_DB_NAME = os.getenv("TEST_DB_NAME")
SECRET_KEY = os.getenv("SECRET_KEY")

CRITICAL_CONTAINMENT_HOURS = 24
MAJOR_CONTAINMENT_HOURS = 72
CORRECTIVE_DUE_DAYS = 30
PREVENTIVE_DUE_DAYS = 60
EFFECTIVENESS_DAYS = 90
REPEAT_WINDOW_DAYS = 180

def database_url(db_name):
    return URL.create(
        "mysql+mysqlconnector", username=DB_USER, password=DB_PASSWORD,
        host=DB_HOST, port=DB_PORT, database=db_name,
    )

def connect_db(db_name):
    if not db_name:
        raise RuntimeError("Set DB_NAME in ncr/.env.")

    return mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=db_name,
    )