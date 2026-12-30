"""Keep implementation evidence when a CAPA is verified."""

from alembic import op
import sqlalchemy as sa


revision = "a81c306f945e"
down_revision = "3bd8d5afeb51"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("capa", sa.Column("implementation_evidence_ref", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("capa", "implementation_evidence_ref")
