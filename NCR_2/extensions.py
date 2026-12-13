
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# Database extension
db = SQLAlchemy()

# Database migration extension
migrate = Migrate()
