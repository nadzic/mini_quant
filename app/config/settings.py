from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: str = Field(default="local", alias="APP_ENV")
    app_name: str = Field(default="mini-quant", alias="APP_NAME")
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")

    postgres_user: str = Field(default="mini_quant", alias="POSTGRES_USER")
    postgres_password: str = Field(default="mini_quant", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="mini_quant", alias="POSTGRES_DB")
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")

    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_db: int = Field(default=0, alias="REDIS_DB")

    signal_only_mode: bool = Field(default=True, alias="SIGNAL_ONLY_MODE")
    run_schedule_cron: str = Field(default="0 20 * * 1-5", alias="RUN_SCHEDULE_CRON")
    default_top_n: int = Field(default=5, alias="DEFAULT_TOP_N")

    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str = Field(default="", alias="TELEGRAM_CHAT_ID")

    data_provider_timeout_sec: int = Field(default=20, alias="DATA_PROVIDER_TIMEOUT_SEC")

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def celery_broker_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def celery_result_backend(self) -> str:
        return self.celery_broker_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
