import asyncio

from rich import print


class BaseExchangeClient:
    def __init__(
        self,
        queue,
    ):
        self.queue = queue

    async def reconnect_delay(self):
        print(
            "reconnecting in 5 seconds"
        )

        await asyncio.sleep(5)
