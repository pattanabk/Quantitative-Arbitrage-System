from collections import defaultdict
from statistics import stdev


class VolatilityTracker:
    def __init__(self):
        self.prices = defaultdict(
            list
        )

    def update(
        self,
        symbol,
        price,
    ):
        self.prices[symbol].append(
            price
        )

        if (
            len(
                self.prices[symbol]
            )
            > 500
        ):
            self.prices[symbol].pop(0)

    def get_volatility(
        self,
        symbol,
    ):
        prices = self.prices[
            symbol
        ]

        if len(prices) < 2:
            return 0.0

        return round(
            stdev(prices),
            8,
        )

    def snapshot(self):
        output = {}

        for symbol in self.prices:
            output[symbol] = (
                self.get_volatility(
                    symbol
                )
            )

        return output
