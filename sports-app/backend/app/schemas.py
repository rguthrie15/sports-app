from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class LeagueOut(BaseModel):
    id: str
    name: str

class TeamOut(BaseModel):
    id: str
    league_id: str
    name: str
    abbrev: str

class GameOut(BaseModel):
    id: str
    league_id: str
    start_time_utc: datetime
    home_team_id: str
    away_team_id: str
    status: str
    period: int
    clock: str
    home_score: int
    away_score: int

class OddsOut(BaseModel):
    game_id: str
    ts_utc: datetime
    sportsbook: str
    spread_home: Optional[float] = None
    spread_away: Optional[float] = None
    total: Optional[float] = None

class PredictionOut(BaseModel):
    game_id: str
    ts_utc: datetime
    model_version: str
    home_win_prob: float
    away_win_prob: float
    model_spread_home: float
    model_total: float
    explanation: dict
