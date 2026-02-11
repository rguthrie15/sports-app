import random
from datetime import date, datetime, timedelta, timezone
from .base import Provider

def _mk_team(league, i):
    return {"id": f"{league}_T{i}", "name": f"{league} Team {i}", "abbrev": f"T{i}"}

class MockProvider(Provider):
    def __init__(self):
        self._games = {}

    async def fetch_games_for_date(self, league_id: str, day: date) -> list[dict]:
        key = (league_id, day.isoformat())
        if key in self._games:
            return self._games[key]

        now = datetime.now(timezone.utc)
        teams = [_mk_team(league_id, i) for i in range(1, 25)]
        games = []
        for g in range(6):
            home = random.choice(teams)
            away = random.choice([t for t in teams if t["id"] != home["id"]])
            start = now.replace(hour=18, minute=0, second=0, microsecond=0) + timedelta(minutes=30*g)
            games.append({
                "id": f"{league_id}_G_{day.isoformat()}_{g}",
                "league_id": league_id,
                "start_time_utc": start,
                "home_team": home,
                "away_team": away,
                "status": "scheduled",
                "period": 0,
                "clock": "",
                "home_score": 0,
                "away_score": 0
            })
        self._games[key] = games
        return games

    async def fetch_live_updates_for_date(self, league_id: str, day: date) -> list[dict]:
        games = await self.fetch_games_for_date(league_id, day)
        updates = []
        for g in games:
            if g["status"] == "scheduled" and random.random() < 0.35:
                g["status"] = "live"
                g["period"] = 1
                g["clock"] = "15:00" if league_id in ("NFL","NCAAF") else "12:00"
            if g["status"] == "live":
                if random.random() < 0.55:
                    g["home_score"] += random.choice([0,1,2,3])
                    g["away_score"] += random.choice([0,1,2,3])
                    g["clock"] = f"{random.randint(0,14):02d}:{random.randint(0,59):02d}"
                if random.random() < 0.08:
                    g["status"] = "final"
            updates.append({
                "id": g["id"],
                "status": g["status"],
                "period": g["period"],
                "clock": g["clock"],
                "home_score": g["home_score"],
                "away_score": g["away_score"],
                "events": []
            })
        return updates

    async def fetch_odds_for_date(self, league_id: str, day: date) -> list[dict]:
        games = await self.fetch_games_for_date(league_id, day)
        out = []
        for g in games:
            spread = random.choice([-7.5,-4.5,-2.5,-1.5,1.5,2.5,4.5,7.5])
            total = random.choice([36.5,41.5,44.5,47.5,51.5]) if league_id in ("NFL","NCAAF") else (
                random.choice([210.5,219.5,227.5,235.5]) if league_id in ("NBA","NCAAM","NCAAW") else random.choice([5.5,6.0,6.5,7.0])
            )
            out.append({
                "game_id": g["id"],
                "sportsbook": "mockbook",
                "spread_home": spread,
                "spread_away": -spread,
                "total": total,
                "prices": {"spread": -110, "total": -110}
            })
        return out
