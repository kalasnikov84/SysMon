from pydantic import BaseModel
from typing import Optional


class MetricRecord(BaseModel):
    timestamp: str
    cpu_percent: float
    ram_percent: float
    ram_used_mb: float
    ram_total_mb: float
    disk_percent: float
    disk_used_gb: float
    disk_total_gb: float


class AlertRecord(BaseModel):
    metric_type: str
    value: float
    threshold: float
    message: str
    timestamp: str


class SettingsUpdate(BaseModel):
    collection_interval: Optional[int] = None
    cpu_threshold: Optional[float] = None
    ram_threshold: Optional[float] = None
    disk_threshold: Optional[float] = None
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    language: Optional[str] = None