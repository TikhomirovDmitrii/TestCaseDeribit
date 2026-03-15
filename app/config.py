import os
from functools import lru_cache

from pydantic import BaseSettings, AnyUrl


class Settings(BaseSettings):
    """Настройки приложения, считываемые из переменных окружения и файла .env."""

    app_name: str = "Deribit Price Service"
    debug: bool = True

    database_url: AnyUrl | None = None

    deribit_base_url: AnyUrl = "https://test.deribit.com/api/v2"

    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"

    class Config:
        """Конфигурация для pydantic BaseSettings."""

        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Возвращает синглтон экземпляр настроек приложения."""
    return Settings()


settings = get_settings()
