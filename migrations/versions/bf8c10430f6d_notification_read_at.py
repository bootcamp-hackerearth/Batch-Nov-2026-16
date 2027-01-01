"""Track when a recipient reads an in-app alert."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision = "bf8c10430f6d"
down_revision = "a81c306f945e"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("notification", sa.Column("read_at", mysql.DATETIME(fsp=6), nullable=True))


def downgrade():
    op.drop_column("notification", "read_at")
