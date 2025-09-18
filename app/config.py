from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/url_shortener"
    redis_url: str = "redis://redis:6379/0"

    # Rate limiting
    rate_limit: int = 10
    window: int = 60

    # Cache
    cache_expire_seconds: int = 60 * 60 * 24  # 24 hours
    negative_cache_ttl: int = 60  # 1 min

    @property
    def sync_database_url(self) -> str:
        return self.database_url.replace("+asyncpg", "+psycopg2")

    class Config:
        env_file = ".env"


settings = Settings()
