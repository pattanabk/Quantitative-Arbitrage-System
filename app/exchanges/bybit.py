import asyncio
import json
from datetime import datetime

import websockets
from rich import print


WS_URL = (
    "wss://stream.bybit.com/v5/public/spot"
)


class BybitOrderBookClient:
    def __init__(
        self,
        queue: asyncio.Queue,
    ):
        self.queue = queue
        self.exchange = "bybit"
        self.symbol = "PAXGUSDT"

    async def connect(self):
        while True:
            try:
                print(
                    "[yellow][bybit] connecting...[/yellow]"
                )

                async with websockets.connect(
                    WS_URL,
                    ping_interval=20,
                    ping_timeout=20,
                ) as websocket:

                    subscribe_payload = {
                        "op": "subscribe",
                        "args": [
                            "orderbook.50.PAXGUSDT"
                        ],
                    }

                    await websocket.send(
                        json.dumps(
                            subscribe_payload
                        )
                    )

                    print(
                        "[green][bybit] connected "
                        "to orderbook stream[/green]"
                    )

                    async for message in websocket:
                        print("[bybit raw]", message[:300])
                        await self.handle_message(message)

            except Exception as e:
                print(
                    f"[red][bybit] error: {e}[/red]"
                )

                print(
                    "[yellow][bybit] reconnecting "
                    "in 5s...[/yellow]"
                )

                await asyncio.sleep(5)

    async def handle_message(
        self,
        message: str,
    ):
        data = json.loads(message)

        if "topic" not in data:
            return

        payload = data.get("data", {})

        bids_raw = payload.get("b", [])
        asks_raw = payload.get("a", [])

        bids = [
            (
                float(price),
                float(size),
            )
            for price, size
            in bids_raw
        ]

        asks = [
            (
                float(price),
                float(size),
            )
            for price, size
            in asks_raw
        ]

        if not bids or not asks:
            return

        orderbook = {
            "exchange": self.exchange,
            "symbol": self.symbol,
            "timestamp": datetime.utcnow(),
            "bids": bids,
            "asks": asks,
        }

        best_bid = bids[0][0]
        best_ask = asks[0][0]

        print(
            f"[magenta][bybit][/magenta] "
            f"Bid={best_bid:.2f} "
            f"Ask={best_ask:.2f}"
        )

        await self.queue.put(orderbook)
