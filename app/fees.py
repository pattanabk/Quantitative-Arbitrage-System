EXCHANGE_FEES = {
    "binance": {
        "maker": 0.001,
        "taker": 0.001,
    },
    "bybit": {
        "maker": 0.001,
        "taker": 0.001,
    },
    "kraken": {
        "maker": 0.0016,
        "taker": 0.0026,
    },
}


class FeeCalculator:
    @staticmethod
    def taker_fee(exchange: str):
        return EXCHANGE_FEES.get(
            exchange,
            {}
        ).get("taker", 0.002)

    @staticmethod
    def calculate_net_spread(
        buy_exchange: str,
        sell_exchange: str,
        buy_price: float,
        sell_price: float,
        slippage_pct: float = 0.0,
    ):
        buy_fee = (
            FeeCalculator.taker_fee(
                buy_exchange
            ) * 100
        )

        sell_fee = (
            FeeCalculator.taker_fee(
                sell_exchange
            ) * 100
        )

        gross_pct = (
            (sell_price - buy_price)
            / buy_price
        ) * 100

        net_pct = (
            gross_pct
            - buy_fee
            - sell_fee
            - slippage_pct
        )

        return {
            "gross_pct": gross_pct,
            "net_pct": net_pct,
        }
