from collections.abc import Sequence
from typing import Optional

from sqlalchemy import Select, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Price


class PriceRepository:
    """Репозиторий для работы с сущностью Price в базе данных."""

    def __init__(self, session: AsyncSession) -> None:
        """Инициализирует репозиторий с переданной сессией БД."""
        self._session = session

    async def add_price(self, ticker: str, price: float, timestamp: int) -> Price:
        """Добавляет новую цену для тикера."""
        obj = Price(ticker=ticker, price=price, timestamp=timestamp)
        self._session.add(obj)
        await self._session.commit()
        await self._session.refresh(obj)
        return obj

    async def get_all_by_ticker(self, ticker: str) -> Sequence[Price]:
        """Возвращает все записи по указанному тикеру."""
        stmt: Select[tuple[Price]] = select(Price).where(Price.ticker == ticker).order_by(Price.timestamp.asc())
        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def get_last_by_ticker(self, ticker: str) -> Optional[Price]:
        """Возвращает последнюю (самую свежую) запись по тикеру."""
        stmt: Select[tuple[Price]] = (
            select(Price).where(Price.ticker == ticker).order_by(desc(Price.timestamp)).limit(1)
        )
        result = await self._session.execute(stmt)
        return result.scalars().first()

    async def get_by_ticker_and_range(
        self,
        ticker: str,
        from_ts: Optional[int],
        to_ts: Optional[int],
    ) -> Sequence[Price]:
        """Возвращает записи по тикеру в указанном диапазоне Unix-времени."""
        stmt: Select[tuple[Price]] = select(Price).where(Price.ticker == ticker)
        if from_ts is not None:
            stmt = stmt.where(Price.timestamp >= from_ts)
        if to_ts is not None:
            stmt = stmt.where(Price.timestamp <= to_ts)
        stmt = stmt.order_by(Price.timestamp.asc())
        result = await self._session.execute(stmt)
        return result.scalars().all()

