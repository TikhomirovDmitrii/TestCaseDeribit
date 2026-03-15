from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PriceBase(BaseModel):
    """Базовая схема цены индекса."""

    ticker: str
    price: float
    timestamp: int = Field(..., description="Unix timestamp в секундах")


class PriceRead(PriceBase):
    """Схема для чтения цены из БД."""

    id: int
    created_at: datetime

    class Config:
        """Настройки pydantic-схемы."""

        from_attributes = True


class PriceFilter(BaseModel):
    """Схема фильтрации цен по диапазону времени."""

    ticker: str
    from_ts: Optional[int] = Field(None, description="Начало диапазона, включительно (Unix seconds)")
    to_ts: Optional[int] = Field(None, description="Конец диапазона, включительно (Unix seconds)")
