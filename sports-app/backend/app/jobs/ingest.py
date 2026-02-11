import asyncio
from datetime import datetime, timezone
from ..settings import settings
from ..providers.mock_provider import MockProvider
from ..providers.hobby_provider import HobbyProvider
from ..websocket import Hub
from ..db import SessionLocal
from .. import crud, models
from ..predictions.service import pregame

def get_provider():
    if settings.provider == "hobby":
        return HobbyProvider()
    return MockProvider()

async def ingest_once(hub: Hub):
    provider = get_provider()
    day = datetime.now(timezone.utc).date()

    for league_id in ["NFL","NBA","NHL","NCAAF","NCAAM","NCAAW"]:
        games = await provider.fetch_games_for_date(league_id, day)

        with SessionLocal() as db:
            crud.upsert_leagues(db)

            for g in games:
                crud.upsert_team(db, g["home_team"]["id"], league_id, g["home_team"]["name"], g["home_team"]["abbrev"])
                crud.upsert_team(db, g["away_team"]["id"], league_id, g["away_team"]["name"], g["away_team"]["abbrev"])

                game_row = {
                    "id": g["id"],
                    "league_id": league_id,
                    "start_time_utc": g["start_time_utc"],
                    "home_team_id": g["home_team"]["id"],
                    "away_team_id": g["away_team"]["id"],
                    "status": g["status"],
                    "period": g["period"],
                    "clock": g["clock"],
                    "home_score": g["home_score"],
                    "away_score": g["away_score"],
                }
                crud.upsert_game(db, game_row)

                existing = crud.latest_prediction(db, g["id"])
                if not existing:
                    p_home, p_away, spread_home, total, expl = pregame(league_id)
                    pred = crud.save_pregame_prediction(db, g["id"], "elo_v1", p_home, p_away, spread_home, total, expl)
                else:
                    pred = existing

                await hub.publish(
                    f"league:{league_id}:{day.isoformat()}",
                    {
                        "type": "game.upsert",
                        "game": game_row,
                        "prediction": {
                            "home_win_prob": pred.home_win_prob,
                            "away_win_prob": pred.away_win_prob,
                            "model_spread_home": pred.model_spread_home,
                            "model_total": pred.model_total,
                        }
                    }
                )

        updates = await provider.fetch_live_updates_for_date(league_id, day)
        with SessionLocal() as db:
            for u in updates:
                g = db.get(models.Game, u["id"])
                if not g:
                    continue
                changed = (g.status != u["status"] or g.period != u["period"] or g.clock != u["clock"] or
                           g.home_score != u["home_score"] or g.away_score != u["away_score"])
                if changed:
                    g.status = u["status"]
                    g.period = u["period"]
                    g.clock = u["clock"]
                    g.home_score = u["home_score"]
                    g.away_score = u["away_score"]
                    db.commit()

                    await hub.publish(f"game:{g.id}", {"type": "game.delta", "delta": {
                        "status": g.status, "period": g.period, "clock": g.clock,
                        "home_score": g.home_score, "away_score": g.away_score
                    }})

        odds = await provider.fetch_odds_for_date(league_id, day)
        with SessionLocal() as db:
            for o in odds:
                crud.add_odds(db, o["game_id"], o.get("sportsbook","market"),
                              o.get("spread_home"), o.get("spread_away"),
                              o.get("total"), o.get("prices",{}))
                await hub.publish(f"game:{o['game_id']}", {"type": "odds.update", "odds": o})

async def run_ingestor(hub: Hub):
    while True:
        try:
            await ingest_once(hub)
        except Exception as e:
            print("INGEST ERROR:", repr(e))
        await asyncio.sleep(settings.ingest_interval_seconds)
