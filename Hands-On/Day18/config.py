
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


# Base configuration
class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")


# Development configuration
class DevelopmentConfig(Config):
    DEBUG = True


# Testing configuration
class TestConfig(Config):
    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"


# Production configuration
class ProductionConfig(Config):
    DEBUG = False

    @staticmethod
    def get_database_url():
        # No default value: raises KeyError if DATABASE_URL is missing
        return os.environ["DATABASE_URL"]
