from alembic import op
import sqlalchemy as sa


revision = "0001_create_requests"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "requests",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("phone", sa.String(length=50), nullable=True),
        sa.Column("comment", sa.String(length=2000), nullable=True),
    )
    op.create_index("ix_requests_id", "requests", ["id"])


def downgrade() -> None:
    op.drop_index("ix_requests_id", table_name="requests")
    op.drop_table("requests")

