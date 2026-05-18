
import asyncio
import random
import time

async def binance_ticker():
    while True:
        data = {
            "exchange": "binance",
            "symbol": "BTCUSDT",
            "bid": 103000 + random.randint(-50, 50),
            "ask": 103001 + random.randint(-50, 50),
            "funding_rate": 0.0001,
            "open_interest": 1500000,
            "timestamp": int(time.time())
        }

        print(data)

        await asyncio.sleep(1)
