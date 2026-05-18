import asyncio
import json
from datetime import datetime

import websockets
from rich import print


DEPTH_STREAM = (
    "wss://stream.binance.com:9443/ws/"
    "paxgusdt@depth20@100ms"
)


class BinanceOrderBookClient:
    def __init__(
        self,
        queue: asyncio.Queue,
    ):
        self.queue = queue

        self.exchange = "binance"
        self.symbol = "PAXGUSDT"

        self.last_bid = None
        self.last_ask = None

        self.message_count = 0

    async def connect(self):
        while True:
            try:
                print(
                    "[yellow][binance][/yellow] "
                    "connecting..."
                )

                async with websockets.connect(
                    DEPTH_STREAM,
                    ping_interval=20,
                    ping_timeout=20,
                    close_timeout=5,
                    max_size=None,
                ) as websocket:

                    print(
                        "[green][binance][/green] "
                        "connected to "
                        "orderbook stream"
                    )

                    async for message in websocket:
                        await self.handle_message(
                            message
                        )

            except Exception as e:
                print(
                    f"[red][binance][/red] "
                    f"connection error: {e}"
                )

                print(
                    "[yellow][binance][/yellow] "
                    "reconnecting in 5s..."
                )

                await asyncio.sleep(5)

    async def handle_message(
        self,
        message: str,
    ):
        try:
            data = json.loads(message)

            bids_raw = data.get(
                "bids",
                [],
            )

            asks_raw = data.get(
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

            # only print when price changes
            if (
                self.last_bid != best_bid
                or self.last_ask != best_ask
            ):
                print(
                    f"[cyan][binance][/cyan] "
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
                f"[red][binance][/red] "
                f"parse error: {e}"
            )
