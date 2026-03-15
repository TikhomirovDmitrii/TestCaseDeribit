from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import settings


class Base(DeclarativeBase):
    """Базовый класс моделей SQLAlchemy."""

    pass


def get_database_url() -> str:
    """Возвращает URL подключения к базе данных."""
    if settings.database_url:
        return str(settings.database_url)
    # Значения по умолчанию для локальной разработки; переопределяются через DATABASE_URL.
    return "postgresql+asyncpg://postgres:postgres@localhost:5432/deribit_prices"


engine: AsyncEngine = create_async_engine(get_database_url(), echo=settings.debug)
async_session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncSession:
    """Провайдит асинхронную сессию БД для зависимостей FastAPI."""
    async with async_session_factory() as session:
        yield session
