import aiohttp
import orjson
from datetime import datetime

from app.models import MarketData
from app.exchanges.base import BaseExchange


class CoinbaseExchange(BaseExchange):

    WS_URL = "wss://ws-feed.exchange.coinbase.com"

    async def connect(self):
        self.session = aiohttp.ClientSession()

    async def stream(self, callback):

        async with self.session.ws_connect(self.WS_URL) as ws:

            subscribe = {
                "type": "subscribe",
                "channels": [
                    {
                        "name": "ticker",
                        "product_ids": ["PAX-USD"]
                    }
                ]
            }

            await ws.send_json(subscribe)

            async for msg in ws:
                try:
                    data = orjson.loads(msg.data)

                    if data.get("type") == "ticker":
                        market = MarketData(
                            exchange="coinbase",
                            symbol="PAXUSD",
                            bid=float(data["best_bid"]),
                            ask=float(data["best_ask"]),
                            timestamp=datetime.utcnow()
                        )

                        await callback(market)

                except Exception:
                    continue
