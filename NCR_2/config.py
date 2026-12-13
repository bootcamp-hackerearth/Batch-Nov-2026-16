
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://"
        + quote_plus(os.getenv("DB_USER", "root"))
        + ":"
        + quote_plus(os.getenv("DB_PASSWORD", ""))
        + "@localhost:3306/ncr"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # NCR repeat detection window
    REPEAT_WINDOW_DAYS = 180
