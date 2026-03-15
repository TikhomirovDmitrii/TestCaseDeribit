import time
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from .celery_app import celery_app
from .db import async_session_factory
from .deribit_client import DeribitClient
from .repositories import PriceRepository

TICKERS = ["btc_usd", "eth_usd"]
"""Список тикеров, для которых нужно периодически получать цены."""


@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):  # type: ignore[no-untyped-def]
    """Регистрирует периодическую задачу Celery на каждые 60 секунд."""
    sender.add_periodic_task(60.0, fetch_and_store_prices.s(), name="fetch deribit prices every minute")


@celery_app.task
def fetch_and_store_prices() -> None:
    """Синхронная точка входа Celery-задачи, запускающая асинхронную логику."""
    import asyncio

    asyncio.run(_fetch_and_store_prices_async())


async def _fetch_and_store_prices_async() -> None:
    """Асинхронная функция, которая запрашивает цены у Deribit и сохраняет их в БД."""
    async with async_session_factory() as session:
        client = DeribitClient()
        repo = PriceRepository(session=session)  # type: ignore[arg-type]

        now_ts = int(time.time())

        for ticker in TICKERS:
            price: Decimal = await client.get_index_price(ticker)
            await _save_price(repo, ticker, price, now_ts)


async def _save_price(repo: PriceRepository, ticker: str, price: Decimal, timestamp: int) -> None:
    """Сохраняет одну цену в репозиторий."""
    await repo.add_price(ticker=ticker, price=float(price), timestamp=timestamp)
