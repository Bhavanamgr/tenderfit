"""create page chunks table"""

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision = "a1f3c9d27b10"
down_revision = "865c0bb533b6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(
        "page_chunks",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("document_id", sa.Integer(), nullable=False),
        sa.Column("page_number", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(768), nullable=False),
        sa.ForeignKeyConstraint(
            ["document_id"],
            ["tender_documents.id"],
            name=op.f("fk_page_chunks_document_id_tender_documents"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_page_chunks")),
    )
    op.create_index(op.f("ix_page_chunks_document_id"), "page_chunks", ["document_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_page_chunks_document_id"), table_name="page_chunks")
    op.drop_table("page_chunks")
