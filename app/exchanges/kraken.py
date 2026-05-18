import asyncio
import json
from datetime import datetime

import websockets
from rich import print


WS_URL = "wss://ws.kraken.com/v2"


class KrakenOrderBookClient:
    def __init__(
        self,
        queue: asyncio.Queue,
    ):
        self.queue = queue

        self.exchange = "kraken"
        self.symbol = "PAXG/USD"

        self.last_bid = None
        self.last_ask = None

        self.message_count = 0

    async def connect(self):
        while True:
            try:
                print(
                    "[yellow][kraken][/yellow] "
                    "connecting..."
                )

                async with websockets.connect(
                    WS_URL,
                    ping_interval=20,
                    ping_timeout=20,
                    close_timeout=5,
                    max_size=None,
                ) as websocket:

                    subscribe_payload = {
                        "method": "subscribe",
                        "params": {
                            "channel": "book",
                            "symbol": [
                                "PAXG/USD"
                            ],
                            "depth": 25,
                        },
                    }

                    await websocket.send(
                        json.dumps(
                            subscribe_payload
                        )
                    )

                    print(
                        "[green][kraken][/green] "
                        "connected to "
                        "orderbook stream"
                    )

                    async for message in websocket:
                        await self.handle_message(
                            message
                        )

            except Exception as e:
                print(
                    f"[red][kraken][/red] "
                    f"connection error: {e}"
                )

                print(
                    "[yellow][kraken][/yellow] "
                    "reconnecting in 5s..."
                )

                await asyncio.sleep(5)

    async def handle_message(
        self,
        message: str,
    ):
        try:
            data = json.loads(message)

            if data.get("channel") != "book":
                return

            payload = data.get("data", [])

            if not payload:
                return

            book = payload[0]

            bids_raw = book.get(
                "bids",
                [],
            )

            asks_raw = book.get(
                "asks",
                [],
            )

            if (
                not bids_raw
                or not asks_raw
            ):
                return

            bids = [
                (
                    float(level["price"]),
                    float(level["qty"]),
                )
                for level in bids_raw
            ]

            asks = [
                (
                    float(level["price"]),
                    float(level["qty"]),
                )
                for level in asks_raw
            ]

            best_bid = bids[0][0]
            best_ask = asks[0][0]

            spread = (
                best_ask - best_bid
            )

            orderbook = {
                "exchange":
                    self.exchange,

                "symbol":
                    self.symbol,

                "timestamp":
                    datetime.utcnow(),

                "bids":
                    bids,

                "asks":
                    asks,
            }

            self.message_count += 1

            if (
                self.last_bid != best_bid
                or self.last_ask != best_ask
            ):
                print(
                    f"[blue][kraken][/blue] "
                    f"Bid={best_bid:.2f} "
                    f"Ask={best_ask:.2f} "
                    f"Spread={spread:.2f} "
                    f"Msgs={self.message_count}"
                )

                self.last_bid = best_bid
                self.last_ask = best_ask

            await self.queue.put(
                orderbook
            )

        except Exception as e:
            print(
                f"[red][kraken][/red] "
                f"parse error: {e}"
            )
