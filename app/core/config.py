from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    database_url: str = 'sqlite+aiosqlite:///./app.db'
    app_secret_key: str = ''
    access_token_expire_minutes: int = Field(default=30, gt=0)
    refresh_token_expire_days: int = Field(default=7, gt=0)
    upload_dir: str = 'uploads'


def get_settings() -> Settings:
    # Do not cache: tests override environment variables per test.
    return Settings()
