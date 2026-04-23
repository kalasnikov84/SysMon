from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    db_path: str = "sysmon.db"
    collection_interval: int = 10
    cpu_threshold: float = 80.0
    ram_threshold: float = 85.0
    disk_threshold: float = 90.0
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    language: str = "en"
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = SettingsConfigDict(
        env_prefix="SYSMON_",
        env_file=".env"
    )


settings = Settings()