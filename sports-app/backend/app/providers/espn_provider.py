from __future__ import annotations

import httpx
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Tuple

class ESPNProvider:
    BASE = "https://site.api.espn.com/apis/site/v2/sports"

    MAP: Dict[str, Tuple[str, str]] = {
        "NFL": ("football", "nfl"),
        "NBA": ("basketball", "nba"),
        "NCAAF": ("football", "college-football"),
        "NCAAM": ("basketball", "mens-college-basketball"),
        "NCAAW": ("basketball", "womens-college-basketball"),
    }

    def _scoreboard_url(self, league_id: str, day: date) -> str:
        sport, league = self.MAP[league_id]
        datestr = day.strftime("%Y%m%d")
        return f"{self.BASE}/{sport}/{league}/scoreboard?dates={datestr}"

    async def _get(self, url: str) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url)
            r.raise_for_status()
            return r.json()

    @staticmethod
    def _parse_team(comp: Dict[str, Any], league_id: str) -> Dict[str, str]:
        team = comp.get("team", {}) or {}
        tid = str(team.get("id", "unknown"))
        name = team.get("displayName") or team.get("name") or "Unknown"
        abbr = team.get("abbreviation") or team.get("shortDisplayName") or name[:3].upper()
        return {"id": f"espn:{league_id}:team:{tid}", "name": name, "abbrev": abbr}

    @staticmethod
    def _status(event: Dict[str, Any]) -> tuple[str, int, str]:
        st = (event.get("status") or {}).get("type") or {}
        state = (st.get("state") or "").lower()
        period = int((event.get("status") or {}).get("period") or 0)
        clock = (event.get("status") or {}).get("displayClock") or ""
        if state == "in":
            return "live", period, clock
        if state == "post":
            return "final", period, clock
        return "scheduled", period, clock

    @staticmethod
    def _start_time(event: Dict[str, Any]) -> datetime:
        dt = event.get("date")
        if not dt:
            return datetime.now(timezone.utc)
        try:
            if dt.endswith("Z"):
                dt = dt.replace("Z", "+00:00")
            return datetime.fromisoformat(dt).astimezone(timezone.utc)
        except Exception:
            return datetime.now(timezone.utc)

    @staticmethod
    def _scores(comps: List[Dict[str, Any]]) -> tuple[int, int]:
        home_score = 0
        away_score = 0
        for c in comps:
            ha = c.get("homeAway")
            try:
                sc = int(c.get("score") or 0)
            except Exception:
                sc = 0
            if ha == "home":
                home_score = sc
            elif ha == "away":
                away_score = sc
        return home_score, away_score

    async def fetch_games_for_date(self, league_id: str, day: date) -> List[dict]:
        url = self._scoreboard_url(league_id, day)
        data = await self._get(url)
        events = data.get("events") or []
        games: List[dict] = []

        for ev in events:
            eid = str(ev.get("id"))
            comps = ((ev.get("competitions") or [{}])[0].get("competitors") or [])
            if len(comps) < 2:
                continue

            home_comp = next((c for c in comps if c.get("homeAway") == "home"), comps[0])
            away_comp = next((c for c in comps if c.get("homeAway") == "away"), comps[1])

            home_team = self._parse_team(home_comp, league_id)
            away_team = self._parse_team(away_comp, league_id)

            status, period, clock = self._status(ev)
            home_score, away_score = self._scores(comps)

            games.append({
                "id": f"espn:{league_id}:event:{eid}",
                "league_id": league_id,
                "start_time_utc": self._start_time(ev),
                "home_team": home_team,
                "away_team": away_team,
                "status": status,
                "period": period,
                "clock": clock,
                "home_score": home_score,
                "away_score": away_score,
            })
        return games

    async def fetch_live_updates_for_date(self, league_id: str, day: date) -> List[dict]:
        games = await self.fetch_games_for_date(league_id, day)
        return [{
            "id": g["id"],
            "status": g["status"],
            "period": g["period"],
            "clock": g["clock"],
            "home_score": g["home_score"],
            "away_score": g["away_score"],
            "events": [],
        } for g in games]
