from __future__ import annotations

import httpx
from datetime import date, datetime, timezone
from typing import Any, Dict, List

class NHLProvider:
    SCHEDULE = "https://statsapi.web.nhl.com/api/v1/schedule?date={date}"
    FEED = "https://statsapi.web.nhl.com/api/v1/game/{gamePk}/feed/live"

    async def _get(self, url: str) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url)
            r.raise_for_status()
            return r.json()

    @staticmethod
    def _dt(iso: str) -> datetime:
        try:
            if iso.endswith("Z"):
                iso = iso.replace("Z", "+00:00")
            return datetime.fromisoformat(iso).astimezone(timezone.utc)
        except Exception:
            return datetime.now(timezone.utc)

    async def fetch_games_for_date(self, league_id: str, day: date) -> List[dict]:
        if league_id != "NHL":
            return []
        data = await self._get(self.SCHEDULE.format(date=day.isoformat()))
        dates = data.get("dates") or []
        if not dates:
            return []
        games: List[dict] = []
        for g in (dates[0].get("games") or []):
            game_pk = g.get("gamePk")
            status = (g.get("status") or {}).get("detailedState", "")
            status_norm = "scheduled"
            if "Final" in status:
                status_norm = "final"
            elif status in ("In Progress", "In Progress - Critical", "Game Over"):
                status_norm = "live"

            home = (g.get("teams") or {}).get("home") or {}
            away = (g.get("teams") or {}).get("away") or {}
            home_team = (home.get("team") or {})
            away_team = (away.get("team") or {})

            games.append({
                "id": f"nhl:game:{game_pk}",
                "league_id": "NHL",
                "start_time_utc": self._dt(g.get("gameDate") or ""),
                "home_team": {
                    "id": f"nhl:team:{home_team.get('id')}",
                    "name": home_team.get("name") or "Home",
                    "abbrev": home_team.get("abbreviation") or home_team.get("name", "H")[:3].upper(),
                },
                "away_team": {
                    "id": f"nhl:team:{away_team.get('id')}",
                    "name": away_team.get("name") or "Away",
                    "abbrev": away_team.get("abbreviation") or away_team.get("name", "A")[:3].upper(),
                },
                "status": status_norm,
                "period": 0,
                "clock": "",
                "home_score": int(home.get("score") or 0),
                "away_score": int(away.get("score") or 0),
            })
        return games

    async def fetch_live_updates_for_date(self, league_id: str, day: date) -> List[dict]:
        if league_id != "NHL":
            return []

        sched = await self._get(self.SCHEDULE.format(date=day.isoformat()))
        dates = sched.get("dates") or []
        if not dates:
            return []

        updates: List[dict] = []
        for g in (dates[0].get("games") or []):
            game_pk = g.get("gamePk")
            status = (g.get("status") or {}).get("detailedState", "")
            is_live = status in ("In Progress", "In Progress - Critical")
            is_final = "Final" in status

            if not (is_live or is_final):
                home = (g.get("teams") or {}).get("home") or {}
                away = (g.get("teams") or {}).get("away") or {}
                updates.append({
                    "id": f"nhl:game:{game_pk}",
                    "status": "scheduled",
                    "period": 0,
                    "clock": "",
                    "home_score": int(home.get("score") or 0),
                    "away_score": int(away.get("score") or 0),
                    "events": [],
                })
                continue

            feed = await self._get(self.FEED.format(gamePk=game_pk))
            linescore = (feed.get("liveData") or {}).get("linescore") or {}
            curr = linescore.get("currentPeriod") or 0
            time_rem = linescore.get("currentPeriodTimeRemaining") or ""
            teams = linescore.get("teams") or {}
            home_score = int((teams.get("home") or {}).get("goals") or 0)
            away_score = int((teams.get("away") or {}).get("goals") or 0)

            updates.append({
                "id": f"nhl:game:{game_pk}",
                "status": "live" if is_live else "final",
                "period": int(curr or 0),
                "clock": time_rem,
                "home_score": home_score,
                "away_score": away_score,
                "events": [],
            })
        return updates
