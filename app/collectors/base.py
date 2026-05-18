
from dataclasses import dataclass

@dataclass
class MarketTick:
    exchange: str
    symbol: str
    bid: float
    ask: float
    funding_rate: float
    open_interest: float
    timestamp: int
