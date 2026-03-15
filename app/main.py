from typing import Annotated, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from .db import Base, engine, get_session
from .repositories import PriceRepository
from .schemas import PriceRead

app = FastAPI(title="Deribit Price Service")
"""Приложение FastAPI, предоставляющее внешнее API для сохранённых цен."""


@app.on_event("startup")
async def on_startup() -> None:
    """Обработчик запуска приложения: создаёт таблицы в базе для тестового задания."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


SessionDep = Annotated[AsyncSession, Depends(get_session)]


@app.get("/prices", response_model=list[PriceRead])
async def get_prices(
    ticker: str = Query(..., description="Тикер, например btc_usd"),
    session: SessionDep = None,
) -> list[PriceRead]:
    """Возвращает все сохранённые записи по указанному тикеру."""
    repo = PriceRepository(session)
    prices = await repo.get_all_by_ticker(ticker)
    return [PriceRead.model_validate(p) for p in prices]


@app.get("/prices/latest", response_model=PriceRead)
async def get_latest_price(
    ticker: str = Query(..., description="Тикер, например btc_usd"),
    session: SessionDep = None,
) -> PriceRead:
    """Возвращает последнюю (самую свежую) цену по тикеру."""
    repo = PriceRepository(session)
    price = await repo.get_last_by_ticker(ticker)
    if price is None:
        raise HTTPException(status_code=404, detail="Нет данных по указанному тикеру")
    return PriceRead.model_validate(price)


@app.get("/prices/by_date", response_model=list[PriceRead])
async def get_prices_by_date(
    ticker: str = Query(..., description="Тикер, например btc_usd"),
    from_ts: Optional[int] = Query(None, description="Начало диапазона (Unix seconds)"),
    to_ts: Optional[int] = Query(None, description="Конец диапазона (Unix seconds)"),
    session: SessionDep = None,
) -> list[PriceRead]:
    """Возвращает записи по тикеру в указанном диапазоне Unix-времени."""
    repo = PriceRepository(session)
    prices = await repo.get_by_ticker_and_range(ticker, from_ts, to_ts)
    return [PriceRead.model_validate(p) for p in prices]
