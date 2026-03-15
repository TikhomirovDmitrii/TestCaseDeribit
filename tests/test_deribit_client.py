import pytest

from app.deribit_client import DeribitClient


@pytest.mark.asyncio
async def test_get_index_price_success(monkeypatch):
    """Проверяем успешное получение цены индекса от клиента Deribit."""

    async def mock_post(self, url, json):
        """Мокаем ответ Deribit с фиксированной ценой индекса."""

        class MockResponse:
            status = 200

            async def json(self):
                return {
                    "jsonrpc": "2.0",
                    "result": {"index_price": 50000.0},
                    "id": 1,
                }

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc, tb):
                return False

        return MockResponse()

    import aiohttp

    monkeypatch.setattr(aiohttp.ClientSession, "post", mock_post)

    client = DeribitClient(base_url="https://test.deribit.com/api/v2")
    price = await client.get_index_price("btc_usd")
    assert float(price) == 50000.0

