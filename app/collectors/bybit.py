
import asyncio
import random
import time

async def bybit_ticker():
    while True:
        data = {
            "exchange": "bybit",
            "symbol": "BTCUSDT",
            "bid": 103100 + random.randint(-50, 50),
            "ask": 103101 + random.randint(-50, 50),
            "funding_rate": 0.00015,
            "open_interest": 1600000,
            "timestamp": int(time.time())
        }

        print(data)

        await asyncio.sleep(1)
