import pytest

from app.repositories import PriceRepository


@pytest.mark.asyncio
async def test_add_and_get_prices(db_session):
    """Проверяем добавление цен и выборки из репозитория."""
    repo = PriceRepository(db_session)

    await repo.add_price(ticker="btc_usd", price=100.0, timestamp=1)
    await repo.add_price(ticker="btc_usd", price=200.0, timestamp=2)
    await repo.add_price(ticker="eth_usd", price=300.0, timestamp=3)

    all_btc = await repo.get_all_by_ticker("btc_usd")
    assert len(all_btc) == 2

    latest_btc = await repo.get_last_by_ticker("btc_usd")
    assert latest_btc is not None
    assert float(latest_btc.price) == 200.0

    ranged = await repo.get_by_ticker_and_range("btc_usd", from_ts=2, to_ts=None)
    assert len(ranged) == 1
    assert ranged[0].timestamp == 2

