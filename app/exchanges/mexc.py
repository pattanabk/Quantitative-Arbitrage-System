import aiohttp
import orjson
from datetime import datetime

from app.models import MarketData
from app.exchanges.base import BaseExchange


class MEXCExchange(BaseExchange):

    WS_URL = "wss://wbs.mexc.com/ws"

    async def connect(self):
        self.session = aiohttp.ClientSession()

    async def stream(self, callback):

        async with self.session.ws_connect(self.WS_URL) as ws:

            sub = {
                "method": "SUBSCRIPTION",
                "params": ["spot@public.bookTicker.v3.api@PAXGUSDT"],
                "id": 1
            }

            await ws.send_json(sub)

            async for msg in ws:
                try:
                    data = orjson.loads(msg.data)

                    if "d" in data:
                        ticker = data["d"]

                        market = MarketData(
                            exchange="mexc",
                            symbol="PAXGUSDT",
                            bid=float(ticker["b"]),
                            ask=float(ticker["a"]),
                            timestamp=datetime.utcnow()
                        )

                        await callback(market)

                except Exception:
                    continue
