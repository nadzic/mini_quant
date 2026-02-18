"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-02-18
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "watchlist",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("symbol", sa.String(length=16), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_watchlist_symbol", "watchlist", ["symbol"], unique=True)

    op.create_table(
        "ruleset_version",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column("config_json", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_ruleset_version_version", "ruleset_version", ["version"], unique=True)

    op.create_table(
        "market_snapshot",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("symbol", sa.String(length=16), nullable=False),
        sa.Column("as_of_date", sa.Date(), nullable=False),
        sa.Column("open", sa.Numeric(14, 4), nullable=False),
        sa.Column("high", sa.Numeric(14, 4), nullable=False),
        sa.Column("low", sa.Numeric(14, 4), nullable=False),
        sa.Column("close", sa.Numeric(14, 4), nullable=False),
        sa.Column("volume", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("symbol", "as_of_date", name="uq_market_symbol_date"),
    )
    op.create_index("ix_market_snapshot_symbol", "market_snapshot", ["symbol"], unique=False)
    op.create_index("ix_market_snapshot_as_of_date", "market_snapshot", ["as_of_date"], unique=False)

    op.create_table(
        "fundamental_snapshot",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("symbol", sa.String(length=16), nullable=False),
        sa.Column("as_of_date", sa.Date(), nullable=False),
        sa.Column("fair_value_gap_pct", sa.Numeric(8, 4), nullable=False),
        sa.Column("net_debt_to_ebitda", sa.Numeric(8, 4), nullable=False),
        sa.Column("interest_coverage", sa.Numeric(8, 4), nullable=False),
        sa.Column("fcf_positive", sa.Boolean(), nullable=False),
        sa.Column("dilution_flag", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("earnings_volatility_flag", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("style_risk_flag", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("symbol", "as_of_date", name="uq_fund_symbol_date"),
    )
    op.create_index("ix_fundamental_snapshot_symbol", "fundamental_snapshot", ["symbol"], unique=False)
    op.create_index("ix_fundamental_snapshot_as_of_date", "fundamental_snapshot", ["as_of_date"], unique=False)

    op.create_table(
        "options_snapshot",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("symbol", sa.String(length=16), nullable=False),
        sa.Column("as_of_date", sa.Date(), nullable=False),
        sa.Column("iv", sa.Numeric(8, 4), nullable=False),
        sa.Column("iv_rank", sa.Numeric(8, 4), nullable=False),
        sa.Column("iv_percentile", sa.Numeric(8, 4), nullable=False),
        sa.Column("suggested_expiry_months", sa.Integer(), nullable=False),
        sa.Column("target_delta", sa.Numeric(8, 4), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("symbol", "as_of_date", name="uq_options_symbol_date"),
    )
    op.create_index("ix_options_snapshot_symbol", "options_snapshot", ["symbol"], unique=False)
    op.create_index("ix_options_snapshot_as_of_date", "options_snapshot", ["as_of_date"], unique=False)

    op.create_table(
        "vix_snapshot",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("as_of_date", sa.Date(), nullable=False),
        sa.Column("close", sa.Numeric(8, 4), nullable=False),
        sa.Column("regime", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("as_of_date", name="uq_vix_date"),
    )
    op.create_index("ix_vix_snapshot_as_of_date", "vix_snapshot", ["as_of_date"], unique=False)

    op.create_table(
        "signal_run",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("run_at", sa.DateTime(), nullable=False),
        sa.Column("as_of_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("top_n", sa.Integer(), nullable=False),
        sa.Column("ruleset_version_id", sa.Integer(), sa.ForeignKey("ruleset_version.id"), nullable=False),
        sa.Column("signal_only_mode", sa.Boolean(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
    )
    op.create_index("ix_signal_run_run_at", "signal_run", ["run_at"], unique=False)
    op.create_index("ix_signal_run_as_of_date", "signal_run", ["as_of_date"], unique=False)
    op.create_index("ix_signal_run_ruleset_version_id", "signal_run", ["ruleset_version_id"], unique=False)

    op.create_table(
        "signal_candidate",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("signal_run_id", sa.Integer(), sa.ForeignKey("signal_run.id"), nullable=False),
        sa.Column("symbol", sa.String(length=16), nullable=False),
        sa.Column("rank", sa.Integer(), nullable=False),
        sa.Column("composite_score", sa.Numeric(8, 4), nullable=False),
        sa.Column("valuation_score", sa.Numeric(8, 4), nullable=False),
        sa.Column("risk_score", sa.Numeric(8, 4), nullable=False),
        sa.Column("technical_score", sa.Numeric(8, 4), nullable=False),
        sa.Column("volatility_score", sa.Numeric(8, 4), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_signal_candidate_signal_run_id", "signal_candidate", ["signal_run_id"], unique=False)
    op.create_index("ix_signal_candidate_symbol", "signal_candidate", ["symbol"], unique=False)

    op.create_table(
        "signal_reason",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("signal_candidate_id", sa.Integer(), sa.ForeignKey("signal_candidate.id"), nullable=False),
        sa.Column("reason_code", sa.String(length=64), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_signal_reason_signal_candidate_id", "signal_reason", ["signal_candidate_id"], unique=False)
    op.create_index("ix_signal_reason_reason_code", "signal_reason", ["reason_code"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_signal_reason_reason_code", table_name="signal_reason")
    op.drop_index("ix_signal_reason_signal_candidate_id", table_name="signal_reason")
    op.drop_table("signal_reason")

    op.drop_index("ix_signal_candidate_symbol", table_name="signal_candidate")
    op.drop_index("ix_signal_candidate_signal_run_id", table_name="signal_candidate")
    op.drop_table("signal_candidate")

    op.drop_index("ix_signal_run_ruleset_version_id", table_name="signal_run")
    op.drop_index("ix_signal_run_as_of_date", table_name="signal_run")
    op.drop_index("ix_signal_run_run_at", table_name="signal_run")
    op.drop_table("signal_run")

    op.drop_index("ix_vix_snapshot_as_of_date", table_name="vix_snapshot")
    op.drop_table("vix_snapshot")

    op.drop_index("ix_options_snapshot_as_of_date", table_name="options_snapshot")
    op.drop_index("ix_options_snapshot_symbol", table_name="options_snapshot")
    op.drop_table("options_snapshot")

    op.drop_index("ix_fundamental_snapshot_as_of_date", table_name="fundamental_snapshot")
    op.drop_index("ix_fundamental_snapshot_symbol", table_name="fundamental_snapshot")
    op.drop_table("fundamental_snapshot")

    op.drop_index("ix_market_snapshot_as_of_date", table_name="market_snapshot")
    op.drop_index("ix_market_snapshot_symbol", table_name="market_snapshot")
    op.drop_table("market_snapshot")

    op.drop_index("ix_ruleset_version_version", table_name="ruleset_version")
    op.drop_table("ruleset_version")

    op.drop_index("ix_watchlist_symbol", table_name="watchlist")
    op.drop_table("watchlist")
