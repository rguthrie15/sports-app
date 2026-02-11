from sqlalchemy.orm import Session
from . import models

def upsert_leagues(db: Session):
    leagues = [
        ("NFL", "NFL"),
        ("NBA", "NBA"),
        ("NHL", "NHL"),
        ("NCAAF", "NCAA Football"),
        ("NCAAM", "NCAA Men's Basketball"),
        ("NCAAW", "NCAA Women's Basketball"),
    ]
    for lid, name in leagues:
        if not db.get(models.League, lid):
            db.add(models.League(id=lid, name=name))
    db.commit()

def upsert_team(db: Session, team_id: str, league_id: str, name: str, abbrev: str):
    t = db.get(models.Team, team_id)
    if not t:
        t = models.Team(id=team_id, league_id=league_id, name=name, abbrev=abbrev)
        db.add(t)
    else:
        t.league_id = league_id
        t.name = name
        t.abbrev = abbrev
    db.commit()

def upsert_game(db: Session, game: dict):
    g = db.get(models.Game, game["id"])
    if not g:
        g = models.Game(**game)
        db.add(g)
    else:
        for k, v in game.items():
            setattr(g, k, v)
    db.commit()

def add_odds(db: Session, game_id: str, sportsbook: str, spread_home, spread_away, total, prices: dict):
    o = models.OddsSnapshot(
        game_id=game_id, sportsbook=sportsbook,
        spread_home=spread_home, spread_away=spread_away, total=total,
        prices=prices or {}
    )
    db.add(o)
    db.commit()
    return o

def latest_odds(db: Session, game_id: str):
    return (
        db.query(models.OddsSnapshot)
        .filter(models.OddsSnapshot.game_id == game_id)
        .order_by(models.OddsSnapshot.ts_utc.desc())
        .first()
    )

def save_pregame_prediction(db: Session, game_id: str, model_version: str, home_p: float, away_p: float, spread_home: float, total: float, explanation: dict):
    p = models.PredictionPregame(
        game_id=game_id,
        model_version=model_version,
        home_win_prob=home_p,
        away_win_prob=away_p,
        model_spread_home=spread_home,
        model_total=total,
        explanation=explanation or {},
    )
    db.add(p)
    db.commit()
    return p

def latest_prediction(db: Session, game_id: str):
    return (
        db.query(models.PredictionPregame)
        .filter(models.PredictionPregame.game_id == game_id)
        .order_by(models.PredictionPregame.ts_utc.desc())
        .first()
    )
