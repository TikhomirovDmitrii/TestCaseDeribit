import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_prices_endpoints(client: AsyncClient, prepopulated_session):
    """Проверка основных эндпоинтов для получения цен."""
    # Получаем все сохранённые значения по тикеру
    resp = await client.get("/prices", params={"ticker": "btc_usd"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2

    # Получаем последнюю цену по тикеру
    resp_latest = await client.get("/prices/latest", params={"ticker": "btc_usd"})
    assert resp_latest.status_code == 200
    latest = resp_latest.json()
    assert latest["timestamp"] == 20

    # Получаем цены по интервалу дат
    resp_range = await client.get(
        "/prices/by_date",
        params={"ticker": "btc_usd", "from_ts": 15},
    )
    assert resp_range.status_code == 200
    ranged = resp_range.json()
    assert len(ranged) == 1
    assert ranged[0]["timestamp"] == 20

