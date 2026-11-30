from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ml_client_id: str = ""
    ml_client_secret: str = ""
    ml_site_id: str = "MLA"
    database_url: str = "postgresql://mlmarket:mlmarket@localhost:5432/mlmarket"
    request_delay_seconds: float = 0.4
    max_pages_per_term: int = 10
    collect_cron_hour: int = 6


settings = Settings()
