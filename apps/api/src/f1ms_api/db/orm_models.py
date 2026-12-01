"""SQLAlchemy 2 Async ORM models for F1MS Modern."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from f1ms_api.db.session import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(UTC)


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(16), default="VIEWER")  # ADMIN | MANAGER | VIEWER
    team_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class Championship(Base):
    __tablename__ = "championships"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(140))
    season_year: Mapped[int] = mapped_column(Integer, default=2025)
    era: Mapped[str] = mapped_column(String(32), default="F1_2024_2026")
    rules_json: Mapped[str] = mapped_column(Text, default="{}")
    status: Mapped[str] = mapped_column(String(24), default="ACTIVE")  # ACTIVE | COMPLETED
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class TeamRecord(Base):
    __tablename__ = "teams"
    __table_args__ = (UniqueConstraint("championship_id", "code", name="uq_team_champ_code"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    championship_id: Mapped[str] = mapped_column(ForeignKey("championships.id", ondelete="CASCADE"), index=True)
    code: Mapped[str] = mapped_column(String(8))
    name: Mapped[str] = mapped_column(String(120))
    primary_color: Mapped[str] = mapped_column(String(16), default="#e10600")
    secondary_color: Mapped[str] = mapped_column(String(16), default="#ffffff")
    budget_usd: Mapped[int] = mapped_column(Integer, default=50_000_000)
    cost_cap_spent_usd: Mapped[int] = mapped_column(Integer, default=0)
    manager_user_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    pending_grid_penalties_json: Mapped[str] = mapped_column(Text, default="{}")
    state_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class GrandPrixRecord(Base):
    __tablename__ = "grand_prix"
    __table_args__ = (UniqueConstraint("championship_id", "round_number", name="uq_gp_round"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    championship_id: Mapped[str] = mapped_column(ForeignKey("championships.id", ondelete="CASCADE"), index=True)
    round_number: Mapped[int] = mapped_column(Integer)
    gp_name: Mapped[str] = mapped_column(String(140))
    circuit_slug: Mapped[str] = mapped_column(String(64))
    is_sprint: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(24), default="SCHEDULED")  # SCHEDULED | PRACTICE_DONE | QUALY_DONE | FINISHED
    seed: Mapped[int] = mapped_column(Integer, default=2025)
    weather_summary: Mapped[str | None] = mapped_column(String(64), nullable=True)
    practice_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    qualifying_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    sprint_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    result_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    snapshots_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    events_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    pit_stops_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    chronicle_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    txt_report: Mapped[str | None] = mapped_column(Text, nullable=True)
    fastest_lap_driver: Mapped[str | None] = mapped_column(String(8), nullable=True)
    fastest_lap_time_s: Mapped[str | None] = mapped_column(String(16), nullable=True)
    driver_of_the_day: Mapped[str | None] = mapped_column(String(8), nullable=True)
    # Anti-fraud HMAC-SHA256 Seal Chain
    security_seal: Mapped[str | None] = mapped_column(String(64), nullable=True)
    prev_chain_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    pre_gp_hash: Mapped[str | None] = mapped_column(String(80), nullable=True)
    result_hash: Mapped[str | None] = mapped_column(String(80), nullable=True)
    blocked_resim_attempts: Mapped[int] = mapped_column(Integer, default=0)


class StrategySubmission(Base):
    __tablename__ = "strategy_submissions"
    __table_args__ = (UniqueConstraint("grand_prix_id", "team_id", name="uq_strat_gp_team"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    grand_prix_id: Mapped[str] = mapped_column(ForeignKey("grand_prix.id", ondelete="CASCADE"), index=True)
    team_id: Mapped[str] = mapped_column(ForeignKey("teams.id", ondelete="CASCADE"), index=True)
    strategy_json: Mapped[str] = mapped_column(Text, default="{}")
    raw_text: Mapped[str] = mapped_column(Text, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class DevProjectLog(Base):
    __tablename__ = "dev_projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    team_id: Mapped[str] = mapped_column(ForeignKey("teams.id", ondelete="CASCADE"), index=True)
    target_category: Mapped[str] = mapped_column(String(24))
    part_name: Mapped[str] = mapped_column(String(32))
    kind: Mapped[str] = mapped_column(String(24))
    cost_usd: Mapped[int] = mapped_column(Integer, default=0)
    atr_spent: Mapped[int] = mapped_column(Integer, default=0)
    cfd_spent: Mapped[int] = mapped_column(Integer, default=0)
    summary: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class ScoutPoolEntry(Base):
    __tablename__ = "scout_pool"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    championship_id: Mapped[str] = mapped_column(ForeignKey("championships.id", ondelete="CASCADE"), index=True)
    candidate_code: Mapped[str] = mapped_column(String(48))
    category: Mapped[str] = mapped_column(String(32))
    name: Mapped[str] = mapped_column(String(120))
    nationality: Mapped[str] = mapped_column(String(8))
    age: Mapped[int] = mapped_column(Integer)
    series: Mapped[str] = mapped_column(String(24))
    estimated_overall: Mapped[int] = mapped_column(Integer)
    true_overall: Mapped[int] = mapped_column(Integer)
    potential: Mapped[int] = mapped_column(Integer)
    salary_demand_usd: Mapped[int] = mapped_column(Integer)
    attributes_json: Mapped[str] = mapped_column(Text, default="{}")
    scouted_by_json: Mapped[str] = mapped_column(Text, default="[]")
    hired_by_team_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class SeasonArchive(Base):
    __tablename__ = "season_archives"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    championship_id: Mapped[str] = mapped_column(ForeignKey("championships.id", ondelete="CASCADE"), index=True)
    season_year: Mapped[int] = mapped_column(Integer)
    era: Mapped[str] = mapped_column(String(32))
    completed_rounds: Mapped[int] = mapped_column(Integer, default=0)
    total_rounds: Mapped[int] = mapped_column(Integer, default=0)
    champion_driver_code: Mapped[str | None] = mapped_column(String(8), nullable=True)
    champion_driver_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    champion_team_code: Mapped[str | None] = mapped_column(String(8), nullable=True)
    champion_team_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    wdc_json: Mapped[str] = mapped_column(Text, default="[]")
    wcc_json: Mapped[str] = mapped_column(Text, default="[]")
    rollover_report_json: Mapped[str] = mapped_column(Text, default="{}")
    archived_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
