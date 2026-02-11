from __future__ import annotations

import httpx
from datetime import date, datetime, timezone
from typing import Any, Dict, List

from ..settings import settings

class OddsAPIProvider:
    BASE = "https://api.the-odds-api.com/v4"
    SPORT_KEY = {
        "NFL": "americanfootball_nfl",
        "NBA": "basketball_nba",
        "NHL": "icehockey_nhl",
        "NCAAF": "americanfootball_ncaaf",
        "NCAAM": "basketball_ncaab",
        "NCAAW": "basketball_ncaaw",
    }

    def is_enabled(self) -> bool:
        return bool(settings.odds_api_key)

    async def fetch_odds_for_date(self, league_id: str, day: date) -> List[dict]:
        if not settings.odds_api_key:
            return []
        sport_key = self.SPORT_KEY.get(league_id)
        if not sport_key:
            return []

        url = f"{self.BASE}/sports/{sport_key}/odds"
        params = {
            "apiKey": settings.odds_api_key,
            "regions": "us",
            "markets": "spreads,totals",
            "oddsFormat": "american",
            "dateFormat": "iso",
        }

        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url, params=params)
            r.raise_for_status()
            data = r.json()

        wanted = day.isoformat()
        out: List[dict] = []

        for ev in data:
            commence = ev.get("commence_time")
            if not commence:
                continue
            cdt = self._dt(commence)
            if cdt.date().isoformat() != wanted:
                continue

            home_team = ev.get("home_team") or ""
            away_team = ev.get("away_team") or ""
            if not home_team or not away_team:
                continue

            bookmakers = ev.get("bookmakers") or []
            if not bookmakers:
                continue
            book = bookmakers[0]
            book_key = book.get("key") or "book"
            markets = book.get("markets") or []

            spread_home = None
            spread_away = None
            total = None
            prices: Dict[str, Any] = {}

            for m in markets:
                mk = m.get("key")
                if mk == "spreads":
                    for o in (m.get("outcomes") or []):
                        name = o.get("name")
                        point = o.get("point")
                        price = o.get("price")
                        if name == home_team:
                            spread_home = point
                            prices["spread_home_price"] = price
                        elif name == away_team:
                            spread_away = point
                            prices["spread_away_price"] = price
                elif mk == "totals":
                    for o in (m.get("outcomes") or []):
                        name = o.get("name")
                        point = o.get("point")
                        price = o.get("price")
                        if total is None and point is not None:
                            total = point
                        if name == "Over":
                            prices["over_price"] = price
                        elif name == "Under":
                            prices["under_price"] = price

            out.append({
                "sportsbook": book_key,
                "home_team": home_team,
                "away_team": away_team,
                "home_abbrev": "",
                "away_abbrev": "",
                "spread_home": spread_home,
                "spread_away": spread_away,
                "total": total,
                "prices": prices,
            })
        return out

    @staticmethod
    def _dt(iso: str) -> datetime:
        if iso.endswith("Z"):
            iso = iso.replace("Z", "+00:00")
        return datetime.fromisoformat(iso).astimezone(timezone.utc)
