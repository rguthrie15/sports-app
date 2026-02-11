from sqlalchemy import String, Integer, DateTime, Float, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from .db import Base

class League(Base):
    __tablename__ = "leagues"
    id: Mapped[str] = mapped_column(String, primary_key=True)  # NFL, NBA, NHL, NCAAF, NCAAM, NCAAW
    name: Mapped[str] = mapped_column(String, nullable=False)

class Team(Base):
    __tablename__ = "teams"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    league_id: Mapped[str] = mapped_column(ForeignKey("leagues.id"), index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    abbrev: Mapped[str] = mapped_column(String, nullable=False)

class Game(Base):
    __tablename__ = "games"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    league_id: Mapped[str] = mapped_column(ForeignKey("leagues.id"), index=True)
    start_time_utc: Mapped[datetime] = mapped_column(DateTime, index=True)
    home_team_id: Mapped[str] = mapped_column(ForeignKey("teams.id"), index=True)
    away_team_id: Mapped[str] = mapped_column(ForeignKey("teams.id"), index=True)

    status: Mapped[str] = mapped_column(String, default="scheduled")  # scheduled/live/final
    period: Mapped[int] = mapped_column(Integer, default=0)
    clock: Mapped[str] = mapped_column(String, default="")
    home_score: Mapped[int] = mapped_column(Integer, default=0)
    away_score: Mapped[int] = mapped_column(Integer, default=0)

class GameEvent(Base):
    __tablename__ = "game_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id"), index=True)
    ts_utc: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    type: Mapped[str] = mapped_column(String, index=True)
    period: Mapped[int] = mapped_column(Integer, default=0)
    clock: Mapped[str] = mapped_column(String, default="")
    team_id: Mapped[str | None] = mapped_column(String, nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)

class OddsSnapshot(Base):
    __tablename__ = "odds_snapshots"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id"), index=True)
    ts_utc: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    sportsbook: Mapped[str] = mapped_column(String, default="market")

    spread_home: Mapped[float | None] = mapped_column(Float, nullable=True)
    spread_away: Mapped[float | None] = mapped_column(Float, nullable=True)
    total: Mapped[float | None] = mapped_column(Float, nullable=True)
    prices: Mapped[dict] = mapped_column(JSON, default=dict)

class PredictionPregame(Base):
    __tablename__ = "predictions_pregame"
    __table_args__ = (UniqueConstraint("game_id", "model_version"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id"), index=True)
    model_version: Mapped[str] = mapped_column(String, default="elo_v1", index=True)
    ts_utc: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    home_win_prob: Mapped[float] = mapped_column(Float)
    away_win_prob: Mapped[float] = mapped_column(Float)
    model_spread_home: Mapped[float] = mapped_column(Float)
    model_total: Mapped[float] = mapped_column(Float)
    explanation: Mapped[dict] = mapped_column(JSON, default=dict)
