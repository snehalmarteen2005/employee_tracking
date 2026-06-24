"""Add embedding_vector to FaceEmbedding

Revision ID: f832b4f31581
Revises: f745dadd805f
Create Date: 2026-06-23 11:42:11.565999

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f832b4f31581'
down_revision: Union[str, None] = 'f745dadd805f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('face_embeddings', sa.Column('embedding_vector', sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column('face_embeddings', 'embedding_vector')
