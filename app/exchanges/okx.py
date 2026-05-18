import aiohttp
import orjson
from datetime import datetime

from app.models import MarketData
from app.exchanges.base import BaseExchange


class OKXExchange(BaseExchange):

    WS_URL = "wss://ws.okx.com:8443/ws/v5/public"

    async def connect(self):
        self.session = aiohttp.ClientSession()

    async def stream(self, callback):

        async with self.session.ws_connect(self.WS_URL) as ws:

            sub = {
                "op": "subscribe",
                "args": [
                    {
                        "channel": "tickers",
                        "instId": "PAXG-USDT"
                    }
                ]
            }

            await ws.send_json(sub)

            async for msg in ws:
                try:
                    data = orjson.loads(msg.data)

                    if "data" in data:
                        ticker = data["data"][0]

                        market = MarketData(
                            exchange="okx",
                            symbol="PAXGUSDT",
                            bid=float(ticker["bidPx"]),
                            ask=float(ticker["askPx"]),
                            timestamp=datetime.utcnow()
                        )

                        await callback(market)

                except Exception:
                    continue
