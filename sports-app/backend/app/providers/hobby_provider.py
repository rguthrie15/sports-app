from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Dict, List, Optional, Tuple

from .base import Provider
from .espn_provider import ESPNProvider
from .nhl_provider import NHLProvider
from .odds_provider import OddsAPIProvider

def _norm_name(s: str) -> str:
    s = (s or "").lower().strip()
    s = re.sub(r"[^a-z0-9\s]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s

@dataclass
class _GameIndexItem:
    game_id: str
    home_name: str
    away_name: str
    home_abbrev: str
    away_abbrev: str

class HobbyProvider(Provider):
    ESPN_LEAGUES = {"NFL", "NBA", "NCAAF", "NCAAM", "NCAAW"}
    NHL_LEAGUES = {"NHL"}

    def __init__(self):
        self.espn = ESPNProvider()
        self.nhl = NHLProvider()
        self.odds = OddsAPIProvider()
        self._idx: Dict[Tuple[str, str], List[_GameIndexItem]] = {}

    async def fetch_games_for_date(self, league_id: str, day: date) -> list[dict]:
        day_iso = day.isoformat()
        if league_id in self.ESPN_LEAGUES:
            games = await self.espn.fetch_games_for_date(league_id, day)
        elif league_id in self.NHL_LEAGUES:
            games = await self.nhl.fetch_games_for_date(league_id, day)
        else:
            games = []

        idx_items: List[_GameIndexItem] = []
        for g in games:
            home = g["home_team"]
            away = g["away_team"]
            idx_items.append(_GameIndexItem(
                game_id=g["id"],
                home_name=_norm_name(home.get("name", "")),
                away_name=_norm_name(away.get("name", "")),
                home_abbrev=_norm_name(home.get("abbrev", "")),
                away_abbrev=_norm_name(away.get("abbrev", "")),
            ))
        self._idx[(league_id, day_iso)] = idx_items
        return games

    async def fetch_live_updates_for_date(self, league_id: str, day: date) -> list[dict]:
        if league_id in self.ESPN_LEAGUES:
            return await self.espn.fetch_live_updates_for_date(league_id, day)
        if league_id in self.NHL_LEAGUES:
            return await self.nhl.fetch_live_updates_for_date(league_id, day)
        return []

    async def fetch_odds_for_date(self, league_id: str, day: date) -> list[dict]:
        if not self.odds.is_enabled():
            return []

        raw = await self.odds.fetch_odds_for_date(league_id, day)
        idx = self._idx.get((league_id, day.isoformat()), [])

        out: List[dict] = []
        for o in raw:
            home = _norm_name(o.get("home_team", ""))
            away = _norm_name(o.get("away_team", ""))
            home_abbrev = _norm_name(o.get("home_abbrev", ""))
            away_abbrev = _norm_name(o.get("away_abbrev", ""))

            matched_game_id: Optional[str] = None

            for it in idx:
                if it.home_name == home and it.away_name == away:
                    matched_game_id = it.game_id
                    break

            if not matched_game_id:
                for it in idx:
                    if it.home_name == away and it.away_name == home:
                        matched_game_id = it.game_id
                        o["_swap"] = True
                        break

            if not matched_game_id and home_abbrev and away_abbrev:
                for it in idx:
                    if it.home_abbrev == home_abbrev and it.away_abbrev == away_abbrev:
                        matched_game_id = it.game_id
                        break
                if not matched_game_id:
                    for it in idx:
                        if it.home_abbrev == away_abbrev and it.away_abbrev == home_abbrev:
                            matched_game_id = it.game_id
                            o["_swap"] = True
                            break

            if not matched_game_id:
                continue

            swap = bool(o.get("_swap"))
            spread_home = o.get("spread_home")
            spread_away = o.get("spread_away")
            if swap:
                spread_home, spread_away = spread_away, spread_home

            out.append({
                "game_id": matched_game_id,
                "sportsbook": o.get("sportsbook", "market"),
                "spread_home": spread_home,
                "spread_away": spread_away,
                "total": o.get("total"),
                "prices": o.get("prices", {}),
            })
        return out
