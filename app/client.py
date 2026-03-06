import hmac
import hashlib
import httpx
from urllib.parse import urlencode

from app.config import settings
from app.logging_config import logger


class BinanceClient:

    def __init__(self):
        self.api_key = settings.BINANCE_API_KEY
        self.secret_key = settings.BINANCE_SECRET_KEY
        self.base_url = settings.BASE_URL

    async def _get_server_time(self):

        url = f"{self.base_url}/fapi/v1/time"

        async with httpx.AsyncClient() as client:
            response = await client.get(url)

        return response.json()["serverTime"]

    def _sign(self, params: dict):

        query_string = urlencode(params)

        signature = hmac.new(
            self.secret_key.encode(),
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()

        return signature

    async def place_order(self, data: dict):

        endpoint = "/fapi/v1/order"

        data["timestamp"] = await self._get_server_time()
        data["recvWindow"] = 5000

        signature = self._sign(data)
        data["signature"] = signature

        headers = {
            "X-MBX-APIKEY": self.api_key
        }

        url = self.base_url + endpoint

        try:

            async with httpx.AsyncClient(timeout=10) as client:

                response = await client.post(
                    url,
                    headers=headers,
                    params=data
                )

                logger.info(f"Request: {data}")
                logger.info(f"Response: {response.text}")

                return response.json()

        except Exception as e:

            logger.error(f"API Error: {str(e)}")
            raise