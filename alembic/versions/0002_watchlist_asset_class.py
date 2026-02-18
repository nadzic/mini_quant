"""add watchlist asset metadata

Revision ID: 0002_watchlist_asset_class
Revises: 0001_initial
Create Date: 2026-02-18
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0002_watchlist_asset_class"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "watchlist",
        sa.Column("asset_class", sa.String(length=24), nullable=False, server_default="EQUITY"),
    )
    op.add_column(
        "watchlist",
        sa.Column("include_in_candidates", sa.Boolean(), nullable=False, server_default=sa.true()),
    )


def downgrade() -> None:
    op.drop_column("watchlist", "include_in_candidates")
    op.drop_column("watchlist", "asset_class")
