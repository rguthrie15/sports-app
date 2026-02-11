from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    redis_url: str

    provider: str = "hobby"  # mock | hobby

    # The Odds API (optional in hobby mode)
    odds_api_key: str = ""

    ingest_interval_seconds: int = 4

settings = Settings()
