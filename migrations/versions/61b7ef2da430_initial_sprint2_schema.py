"""Create the seven Sprint 2 tables and protect the audit log."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = '61b7ef2da430'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('transition_log',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('entity', sa.Enum('ncr', 'capa'), nullable=False),
        sa.Column('entity_id', sa.Uuid(), nullable=False),
        sa.Column('from_status', sa.Text(), nullable=False),
        sa.Column('to_status', sa.Text(), nullable=False),
        sa.Column('actor', sa.Text(), nullable=False),
        sa.Column('at', mysql.DATETIME(fsp=6), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('transition_log', schema=None) as batch_op:
        batch_op.create_index('ix_log_entity', ['entity', 'entity_id', 'id'], unique=False)

    # R-08: Keep the audit log append-only even for direct SQL writes.
    op.execute("""
        CREATE TRIGGER prevent_log_update
        BEFORE UPDATE ON transition_log FOR EACH ROW
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit entries cannot be changed'
    """)
    op.execute("""
        CREATE TRIGGER prevent_log_delete
        BEFORE DELETE ON transition_log FOR EACH ROW
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit entries cannot be changed'
    """)

    op.create_table('users',
        sa.Column('user_id', sa.String(length=64), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('role', sa.Enum('inspector', 'quality_engineer', 'quality_manager', 'department_owner', 'auditor'), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='1', nullable=False),
        sa.PrimaryKeyConstraint('user_id')
    )
    op.create_table('ncr',
        sa.Column('ncr_id', sa.Uuid(), nullable=False),
        sa.Column('source', sa.Enum('incoming', 'in_process', 'final', 'customer', 'audit'), nullable=False),
        sa.Column('item_id', sa.Text(), nullable=False),
        sa.Column('lot_id', sa.Uuid(), nullable=True),
        sa.Column('serial_no', sa.Text(), nullable=True),
        sa.Column('quantity', sa.Numeric(precision=12, scale=3), nullable=False),
        sa.Column('severity', sa.Enum('minor', 'major', 'critical'), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('status', sa.Enum('open', 'contained', 'investigating', 'capa_open', 'verifying', 'closed'), nullable=False),
        sa.Column('repeat_flag', sa.Boolean(), nullable=False),
        sa.Column('detected_at', mysql.DATETIME(fsp=6), nullable=False),
        sa.Column('detected_by', sa.Text(), nullable=False),
        sa.Column('closing_note', sa.Text(), nullable=True),
        sa.Column('closed_by', sa.Text(), nullable=True),
        sa.Column('closed_at', mysql.DATETIME(fsp=6), nullable=True),
        sa.PrimaryKeyConstraint('ncr_id')
    )
    with op.batch_alter_table('ncr', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_ncr_detected_at'), ['detected_at'], unique=False)

    op.create_table('capa',
        sa.Column('capa_id', sa.Uuid(), nullable=False),
        sa.Column('ncr_id', sa.Uuid(), nullable=False),
        sa.Column('type', sa.Enum('corrective', 'preventive'), nullable=False),
        sa.Column('action', sa.Text(), nullable=False),
        sa.Column('owner', sa.Text(), nullable=False),
        sa.Column('due_date', sa.Date(), nullable=False),
        sa.Column('status', sa.Enum('open', 'in_progress', 'implemented', 'verified', 'closed'), server_default='open', nullable=False),
        sa.Column('implemented_at', mysql.DATETIME(fsp=6), nullable=True),
        sa.Column('effectiveness_check_due', sa.Date(), sa.Computed('DATE(implemented_at) + INTERVAL 90 DAY', ), nullable=True),
        sa.Column('effectiveness_result', sa.Enum('effective', 'not_effective'), nullable=True),
        sa.Column('evidence_ref', sa.Text(), nullable=True),
        sa.Column('verified_by', sa.Text(), nullable=True),
        sa.Column('verified_at', mysql.DATETIME(fsp=6), nullable=True),
        sa.ForeignKeyConstraint(['ncr_id'], ['ncr.ncr_id'], ),
        sa.PrimaryKeyConstraint('capa_id')
    )
    with op.batch_alter_table('capa', schema=None) as batch_op:
        batch_op.create_index('ix_capa_status_due', ['status', 'due_date'], unique=False)

    op.create_table('containment',
        sa.Column('containment_id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('ncr_id', sa.Uuid(), nullable=False),
        sa.Column('action', sa.Text(), nullable=False),
        sa.Column('owner', sa.Text(), nullable=False),
        sa.Column('due_at', mysql.DATETIME(fsp=6), nullable=False),
        sa.Column('done_at', mysql.DATETIME(fsp=6), nullable=True),
        sa.Column('lot_hold', sa.Boolean(create_constraint=True), nullable=False),
        sa.ForeignKeyConstraint(['ncr_id'], ['ncr.ncr_id'], ),
        sa.PrimaryKeyConstraint('containment_id')
    )
    op.create_table('rca',
        sa.Column('ncr_id', sa.Uuid(), nullable=False),
        sa.Column('method', sa.Enum('5why', 'fishbone'), nullable=False),
        sa.Column('problem_statement', sa.Text(), nullable=False),
        sa.Column('cause_chain', sa.JSON(), nullable=False),
        sa.Column('root_cause_category', sa.Enum('man', 'machine', 'material', 'method', 'measurement', 'environment'), nullable=False),
        sa.Column('created_by', sa.Text(), nullable=False),
        sa.Column('created_at', mysql.DATETIME(fsp=6), nullable=False),
        sa.Column('status', sa.Enum('pending', 'approved', 'needs_revision'), server_default='pending', nullable=False),
        sa.Column('approved_by', sa.Text(), nullable=True),
        sa.Column('approved_at', mysql.DATETIME(fsp=6), nullable=True),
        sa.ForeignKeyConstraint(['ncr_id'], ['ncr.ncr_id'], ),
        sa.PrimaryKeyConstraint('ncr_id')
    )
    op.create_table('notification',
        sa.Column('notification_id', sa.Uuid(), nullable=False),
        sa.Column('ncr_id', sa.Uuid(), nullable=False),
        sa.Column('capa_id', sa.Uuid(), nullable=True),
        sa.Column('recipient_id', sa.String(length=64), nullable=False),
        sa.Column('type', sa.Enum('critical', 'effectiveness', 'overdue'), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('created_at', mysql.DATETIME(fsp=6), nullable=False),
        sa.Column('sent_at', mysql.DATETIME(fsp=6), nullable=True),
        sa.Column('status', sa.Enum('pending', 'sent', 'failed'), server_default='pending', nullable=False),
        sa.Column('dedup_key', sa.String(length=180), nullable=False),
        sa.ForeignKeyConstraint(['capa_id'], ['capa.capa_id'], ),
        sa.ForeignKeyConstraint(['ncr_id'], ['ncr.ncr_id'], ),
        sa.PrimaryKeyConstraint('notification_id'),
        sa.UniqueConstraint('dedup_key')
    )
    with op.batch_alter_table('notification', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_notification_recipient_id'), ['recipient_id'], unique=False)



def downgrade():
    with op.batch_alter_table('notification', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_notification_recipient_id'))

    op.drop_table('notification')
    op.drop_table('rca')
    op.drop_table('containment')
    with op.batch_alter_table('capa', schema=None) as batch_op:
        batch_op.drop_index('ix_capa_status_due')

    op.drop_table('capa')
    with op.batch_alter_table('ncr', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_ncr_detected_at'))

    op.drop_table('ncr')
    op.drop_table('users')
    op.execute('DROP TRIGGER IF EXISTS prevent_log_delete')
    op.execute('DROP TRIGGER IF EXISTS prevent_log_update')
    with op.batch_alter_table('transition_log', schema=None) as batch_op:
        batch_op.drop_index('ix_log_entity')

    op.drop_table('transition_log')
