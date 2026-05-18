from typing import List
from typing import Tuple


class OrderBookAnalyzer:
    @staticmethod
    def weighted_average_fill_price(
        levels: List[Tuple[float, float]],
        target_size: float,
    ):
        remaining = target_size

        total_cost = 0.0
        filled = 0.0

        for price, size in levels:
            if remaining <= 0:
                break

            trade_size = min(
                size,
                remaining,
            )

            total_cost += (
                trade_size * price
            )

            filled += trade_size

            remaining -= trade_size

        if filled == 0:
            return None

        return total_cost / filled

    @staticmethod
    def slippage_pct(
        top_price: float,
        avg_fill_price: float,
    ):
        if avg_fill_price is None:
            return 999.0

        return abs(
            avg_fill_price - top_price
        ) / top_price * 100

    @staticmethod
    def executable_size(
        bids: List[Tuple[float, float]],
        asks: List[Tuple[float, float]],
    ):
        bid_liquidity = sum(
            size for _, size in bids
        )

        ask_liquidity = sum(
            size for _, size in asks
        )

        return min(
            bid_liquidity,
            ask_liquidity,
        )
