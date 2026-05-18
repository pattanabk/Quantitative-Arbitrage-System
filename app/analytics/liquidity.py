class LiquidityAnalyzer:
    @staticmethod
    def total_liquidity(levels):
        return round(
            sum(
                size
                for _, size in levels
            ),
            4,
        )

    @staticmethod
    def top_n_liquidity(
        levels,
        depth=5,
    ):
        return round(
            sum(
                size
                for _, size
                in levels[:depth]
            ),
            4,
        )

    @staticmethod
    def imbalance(
        bids,
        asks,
    ):
        bid_liq = (
            LiquidityAnalyzer
            .total_liquidity(
                bids
            )
        )

        ask_liq = (
            LiquidityAnalyzer
            .total_liquidity(
                asks
            )
        )

        total = (
            bid_liq + ask_liq
        )

        if total == 0:
            return 0.0

        return round(
            (
                bid_liq - ask_liq
            ) / total,
            4,
        )

    @staticmethod
    def snapshot(
        bids,
        asks,
    ):
        return {
            "bid_liquidity":
                LiquidityAnalyzer
                .total_liquidity(
                    bids
                ),

            "ask_liquidity":
                LiquidityAnalyzer
                .total_liquidity(
                    asks
                ),

            "top5_bid_liquidity":
                LiquidityAnalyzer
                .top_n_liquidity(
                    bids,
                    5,
                ),

            "top5_ask_liquidity":
                LiquidityAnalyzer
                .top_n_liquidity(
                    asks,
                    5,
                ),

            "imbalance":
                LiquidityAnalyzer
                .imbalance(
                    bids,
                    asks,
                ),
        }
