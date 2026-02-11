from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone, date
from ..db import SessionLocal
from .. import models, crud
from ..schemas import LeagueOut, TeamOut, GameOut, OddsOut, PredictionOut

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/v1/leagues", response_model=list[LeagueOut])
def leagues(db: Session = Depends(get_db)):
    return db.query(models.League).all()

@router.get("/v1/teams", response_model=list[TeamOut])
def teams(league: str, db: Session = Depends(get_db)):
    return (
        db.query(models.Team)
        .filter(models.Team.league_id == league)
        .order_by(models.Team.abbrev.asc())
        .all()
    )

@router.get("/v1/teams/{team_id}", response_model=TeamOut)
def team(team_id: str, db: Session = Depends(get_db)):
    t = db.get(models.Team, team_id)
    if not t:
        raise HTTPException(404, "Team not found")
    return t

@router.get("/v1/games", response_model=list[GameOut])
def games(league: str, day: str, db: Session = Depends(get_db)):
    d = date.fromisoformat(day)
    start = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
    end = start.replace(hour=23, minute=59, second=59)
    return (
        db.query(models.Game)
        .filter(models.Game.league_id == league)
        .filter(models.Game.start_time_utc >= start)
        .filter(models.Game.start_time_utc <= end)
        .order_by(models.Game.start_time_utc.asc())
        .all()
    )

@router.get("/v1/games/{game_id}", response_model=GameOut)
def game(game_id: str, db: Session = Depends(get_db)):
    g = db.get(models.Game, game_id)
    if not g:
        raise HTTPException(404, "Game not found")
    return g

@router.get("/v1/games/{game_id}/odds/latest", response_model=OddsOut)
def odds_latest(game_id: str, db: Session = Depends(get_db)):
    o = crud.latest_odds(db, game_id)
    if not o:
        raise HTTPException(404, "Odds not found")
    return OddsOut(
        game_id=o.game_id, ts_utc=o.ts_utc, sportsbook=o.sportsbook,
        spread_home=o.spread_home, spread_away=o.spread_away, total=o.total
    )

@router.get("/v1/games/{game_id}/prediction", response_model=PredictionOut)
def prediction(game_id: str, db: Session = Depends(get_db)):
    p = crud.latest_prediction(db, game_id)
    if not p:
        raise HTTPException(404, "Prediction not found")
    return PredictionOut(
        game_id=p.game_id, ts_utc=p.ts_utc, model_version=p.model_version,
        home_win_prob=p.home_win_prob, away_win_prob=p.away_win_prob,
        model_spread_home=p.model_spread_home, model_total=p.model_total,
        explanation=p.explanation
    )
