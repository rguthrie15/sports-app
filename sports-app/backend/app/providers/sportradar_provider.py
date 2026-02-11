# Not used in hobby version. Placeholder so imports won't fail if you later add it.
from .base import Provider
from datetime import date

class SportradarProvider(Provider):
    async def fetch_games_for_date(self, league_id: str, day: date) -> list[dict]:
        raise NotImplementedError
    async def fetch_live_updates_for_date(self, league_id: str, day: date) -> list[dict]:
        raise NotImplementedError
    async def fetch_odds_for_date(self, league_id: str, day: date) -> list[dict]:
        raise NotImplementedError
