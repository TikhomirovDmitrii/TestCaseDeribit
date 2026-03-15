import asyncio
from collections.abc import AsyncGenerator

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db import Base
from app.main import app as fastapi_app


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Создаёт общий асинхронный engine для тестовой SQLite-базы."""
    engine = create_async_engine(TEST_DATABASE_URL, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Предоставляет новую асинхронную сессию БД для каждого теста."""
    async_session = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session


@pytest.fixture
async def prepopulated_session(db_session: AsyncSession) -> AsyncGenerator[AsyncSession, None]:
    """Сессия БД с заранее добавленными тестовыми данными по тикеру btc_usd."""
    from app.repositories import PriceRepository

    repo = PriceRepository(db_session)
    await repo.add_price("btc_usd", 100.0, 10)
    await repo.add_price("btc_usd", 200.0, 20)
    yield db_session


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """HTTP-клиент для тестирования FastAPI с переопределённой сессией БД."""
    from app import db as app_db

    async def override_get_session():
        """Переопределяет зависимость get_session для использования тестовой сессии."""
        yield db_session

    fastapi_app.dependency_overrides[app_db.get_session] = override_get_session

    async with AsyncClient(app=fastapi_app, base_url="http://test") as ac:
        yield ac

