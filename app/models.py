from dataclasses import dataclass
from datetime import datetime
from typing import List, Tuple

from pydantic import BaseModel


# =========================
# Realtime Market Models
# =========================

class MarketData(BaseModel):
    exchange: str
    symbol: str
    bid: float
    ask: float
    timestamp: datetime


class NormalizedMarketData(BaseModel):
    exchange: str
    symbol: str
    bid: float
    ask: float
    spread: float
    mid_price: float
    timestamp: datetime


# =========================
# Orderbook Models
# =========================

@dataclass
class OrderBook:
    exchange: str
    symbol: str
    bids: List[Tuple[float, float]]
    asks: List[Tuple[float, float]]
    timestamp: datetime


# =========================
# Arbitrage Opportunity
# =========================

@dataclass
class ArbitrageOpportunity:
    symbol: str

    buy_exchange: str
    sell_exchange: str

    buy_price: float
    sell_price: float

    gross_spread_pct: float
    net_spread_pct: float

    executable_size: float
    estimated_profit_usd: float

    duration_ms: int

    first_seen: datetime
    last_seen: datetime
