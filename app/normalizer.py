from app.models import (
    MarketData,
    NormalizedMarketData,
)


SYMBOL_MAP = {
    "PAXGUSDT": "PAXG",
    "PAXG/USD": "PAXG",

    "BTCUSDT": "BTC",
    "BTC/USD": "BTC",

    "ETHUSDT": "ETH",
    "ETH/USD": "ETH",
}


EXCHANGE_MAP = {
    "Binance": "binance",
    "Kraken": "kraken",
}


def normalize_symbol(symbol):
    return SYMBOL_MAP.get(
        symbol,
        symbol,
    )


def normalize_exchange(exchange):
    return EXCHANGE_MAP.get(
        exchange,
        exchange,
    )


class MarketNormalizer:

    @staticmethod
    def normalize(data: MarketData):

        normalized_symbol = normalize_symbol(
            data.symbol
        )

        normalized_exchange = normalize_exchange(
            data.exchange
        )

        spread = data.ask - data.bid

        mid_price = (
            data.ask + data.bid
        ) / 2

        return NormalizedMarketData(
            exchange=normalized_exchange,
            symbol=normalized_symbol,
            bid=data.bid,
            ask=data.ask,
            spread=spread,
            mid_price=mid_price,
            timestamp=data.timestamp
        )
