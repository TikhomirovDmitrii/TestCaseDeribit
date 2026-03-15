from decimal import Decimal

import aiohttp

from .config import settings


class DeribitClientError(Exception):
    """Исключение клиента Deribit при ошибках запроса или ответа."""

    pass


class DeribitClient:
    """Клиент для получения данных с биржи Deribit."""

    def __init__(self, base_url: str | None = None) -> None:
        """Инициализирует клиента с базовым URL API Deribit."""
        self.base_url = base_url or str(settings.deribit_base_url)

    async def get_index_price(self, index_name: str) -> Decimal:
        """Возвращает текущую цену индекса по имени индекса."""
        url = f"{self.base_url}/public/get_index_price"
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "public/get_index_price",
            "params": {"index_name": index_name},
        }

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, json=payload) as resp:
                if resp.status != 200:
                    raise DeribitClientError(f"HTTP {resp.status} от Deribit")

                data = await resp.json()

        if "error" in data:
            raise DeribitClientError(str(data["error"]))

        try:
            price = Decimal(str(data["result"]["index_price"]))
        except Exception as exc:  # noqa: BLE001
            raise DeribitClientError("Некорректная структура ответа Deribit") from exc

        return price
