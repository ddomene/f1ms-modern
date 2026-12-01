"""Initial F1MS Modern schema including SeasonArchive history.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-01 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("username", sa.String(length=64), nullable=False),
        sa.Column("email", sa.String(length=128), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("team_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_username", "users", ["username"], unique=True)
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "championships",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=140), nullable=False),
        sa.Column("season_year", sa.Integer(), nullable=False),
        sa.Column("era", sa.String(length=32), nullable=False),
        sa.Column("rules_json", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_championships_slug", "championships", ["slug"], unique=True)

    op.create_table(
        "teams",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("championship_id", sa.String(length=36), nullable=False),
        sa.Column("code", sa.String(length=8), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("primary_color", sa.String(length=16), nullable=False),
        sa.Column("secondary_color", sa.String(length=16), nullable=False),
        sa.Column("budget_usd", sa.Integer(), nullable=False),
        sa.Column("cost_cap_spent_usd", sa.Integer(), nullable=False),
        sa.Column("manager_user_id", sa.String(length=36), nullable=True),
        sa.Column("pending_grid_penalties_json", sa.Text(), nullable=False),
        sa.Column("state_json", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["championship_id"], ["championships.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("championship_id", "code", name="uq_team_champ_code"),
    )
    op.create_index("ix_teams_championship_id", "teams", ["championship_id"], unique=False)

    op.create_table(
        "grand_prix",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("championship_id", sa.String(length=36), nullable=False),
        sa.Column("round_number", sa.Integer(), nullable=False),
        sa.Column("gp_name", sa.String(length=140), nullable=False),
        sa.Column("circuit_slug", sa.String(length=64), nullable=False),
        sa.Column("is_sprint", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("seed", sa.Integer(), nullable=False),
        sa.Column("weather_summary", sa.String(length=64), nullable=True),
        sa.Column("practice_json", sa.Text(), nullable=True),
        sa.Column("qualifying_json", sa.Text(), nullable=True),
        sa.Column("sprint_json", sa.Text(), nullable=True),
        sa.Column("result_json", sa.Text(), nullable=True),
        sa.Column("snapshots_json", sa.Text(), nullable=True),
        sa.Column("events_json", sa.Text(), nullable=True),
        sa.Column("pit_stops_json", sa.Text(), nullable=True),
        sa.Column("chronicle_json", sa.Text(), nullable=True),
        sa.Column("txt_report", sa.Text(), nullable=True),
        sa.Column("fastest_lap_driver", sa.String(length=8), nullable=True),
        sa.Column("fastest_lap_time_s", sa.String(length=16), nullable=True),
        sa.Column("driver_of_the_day", sa.String(length=8), nullable=True),
        sa.Column("security_seal", sa.String(length=64), nullable=True),
        sa.Column("prev_chain_hash", sa.String(length=64), nullable=True),
        sa.Column("pre_gp_hash", sa.String(length=80), nullable=True),
        sa.Column("result_hash", sa.String(length=80), nullable=True),
        sa.Column("blocked_resim_attempts", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["championship_id"], ["championships.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("championship_id", "round_number", name="uq_gp_round"),
    )
    op.create_index("ix_grand_prix_championship_id", "grand_prix", ["championship_id"], unique=False)

    op.create_table(
        "strategy_submissions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("grand_prix_id", sa.String(length=36), nullable=False),
        sa.Column("team_id", sa.String(length=36), nullable=False),
        sa.Column("strategy_json", sa.Text(), nullable=False),
        sa.Column("raw_text", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["grand_prix_id"], ["grand_prix.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["team_id"], ["teams.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("grand_prix_id", "team_id", name="uq_strat_gp_team"),
    )
    op.create_index(
        "ix_strategy_submissions_grand_prix_id", "strategy_submissions", ["grand_prix_id"], unique=False
    )
    op.create_index(
        "ix_strategy_submissions_team_id", "strategy_submissions", ["team_id"], unique=False
    )

    op.create_table(
        "dev_projects",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("team_id", sa.String(length=36), nullable=False),
        sa.Column("target_category", sa.String(length=24), nullable=False),
        sa.Column("part_name", sa.String(length=32), nullable=False),
        sa.Column("kind", sa.String(length=24), nullable=False),
        sa.Column("cost_usd", sa.Integer(), nullable=False),
        sa.Column("atr_spent", sa.Integer(), nullable=False),
        sa.Column("cfd_spent", sa.Integer(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["team_id"], ["teams.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_dev_projects_team_id", "dev_projects", ["team_id"], unique=False)

    op.create_table(
        "scout_pool",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("championship_id", sa.String(length=36), nullable=False),
        sa.Column("candidate_code", sa.String(length=48), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("nationality", sa.String(length=8), nullable=False),
        sa.Column("age", sa.Integer(), nullable=False),
        sa.Column("series", sa.String(length=24), nullable=False),
        sa.Column("estimated_overall", sa.Integer(), nullable=False),
        sa.Column("true_overall", sa.Integer(), nullable=False),
        sa.Column("potential", sa.Integer(), nullable=False),
        sa.Column("salary_demand_usd", sa.Integer(), nullable=False),
        sa.Column("attributes_json", sa.Text(), nullable=False),
        sa.Column("scouted_by_json", sa.Text(), nullable=False),
        sa.Column("hired_by_team_id", sa.String(length=36), nullable=True),
        sa.ForeignKeyConstraint(["championship_id"], ["championships.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_scout_pool_championship_id", "scout_pool", ["championship_id"], unique=False)

    op.create_table(
        "season_archives",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("championship_id", sa.String(length=36), nullable=False),
        sa.Column("season_year", sa.Integer(), nullable=False),
        sa.Column("era", sa.String(length=32), nullable=False),
        sa.Column("completed_rounds", sa.Integer(), nullable=False),
        sa.Column("total_rounds", sa.Integer(), nullable=False),
        sa.Column("champion_driver_code", sa.String(length=8), nullable=True),
        sa.Column("champion_driver_name", sa.String(length=120), nullable=True),
        sa.Column("champion_team_code", sa.String(length=8), nullable=True),
        sa.Column("champion_team_name", sa.String(length=120), nullable=True),
        sa.Column("wdc_json", sa.Text(), nullable=False),
        sa.Column("wcc_json", sa.Text(), nullable=False),
        sa.Column("rollover_report_json", sa.Text(), nullable=False),
        sa.Column("archived_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["championship_id"], ["championships.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_season_archives_championship_id", "season_archives", ["championship_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_season_archives_championship_id", table_name="season_archives")
    op.drop_table("season_archives")
    op.drop_index("ix_scout_pool_championship_id", table_name="scout_pool")
    op.drop_table("scout_pool")
    op.drop_index("ix_dev_projects_team_id", table_name="dev_projects")
    op.drop_table("dev_projects")
    op.drop_index("ix_strategy_submissions_team_id", table_name="strategy_submissions")
    op.drop_index("ix_strategy_submissions_grand_prix_id", table_name="strategy_submissions")
    op.drop_table("strategy_submissions")
    op.drop_index("ix_grand_prix_championship_id", table_name="grand_prix")
    op.drop_table("grand_prix")
    op.drop_index("ix_teams_championship_id", table_name="teams")
    op.drop_table("teams")
    op.drop_index("ix_championships_slug", table_name="championships")
    op.drop_table("championships")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")
