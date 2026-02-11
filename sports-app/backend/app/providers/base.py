from abc import ABC, abstractmethod
from datetime import date

class Provider(ABC):
    @abstractmethod
    async def fetch_games_for_date(self, league_id: str, day: date) -> list[dict]:
        ...

    @abstractmethod
    async def fetch_live_updates_for_date(self, league_id: str, day: date) -> list[dict]:
        ...

    @abstractmethod
    async def fetch_odds_for_date(self, league_id: str, day: date) -> list[dict]:
        ...
