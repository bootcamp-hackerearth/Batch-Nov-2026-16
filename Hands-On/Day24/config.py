
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig:
    # Separate database used only by pytest
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'test_trainees.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    TESTING = True
