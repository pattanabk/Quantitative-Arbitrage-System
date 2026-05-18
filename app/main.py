import asyncio
import uvloop

from collections import defaultdict
from datetime import datetime

from app.db import DatabaseManager

from app.exchanges.binance import (
    BinanceOrderBookClient,
)

from app.exchanges.bybit import (
    BybitOrderBookClient,
)

from app.utils.logger import (
    setup_logger,
)


# =========================================================
# asyncio
# =========================================================

asyncio.set_event_loop_policy(
    uvloop.EventLoopPolicy()
)

logger = setup_logger()

db = DatabaseManager()

# =========================================================
# constants
# =========================================================

SYMBOL = "PAXGUSDT"

MIN_DIVERGENCE_PCT = 0.03

# =========================================================
# global state
# =========================================================

market_state = {}

tracker = defaultdict(
    lambda: {
        "first_seen": None,
        "max_divergence": 0,
        "max_spread": 0,
    }
)

last_insert_time = {}

# =========================================================
# volatility
# =========================================================

def calculate_volatility(
    bid,
    ask,
):

    mid = (
        bid + ask
    ) / 2

    spread = (
        ask - bid
    )

    if mid <= 0:
        return 0

    return (
        spread / mid
    ) * 100


# =========================================================
# processor
# =========================================================

async def process_orderbooks(
    queue: asyncio.Queue,
):

    last_state = {}

    while True:

        orderbook = await queue.get()

        try:

            exchange = orderbook[
                "exchange"
            ]

            bids = orderbook[
                "bids"
            ]

            asks = orderbook[
                "asks"
            ]

            if not bids or not asks:
                continue

            # =====================================
            # top of book
            # =====================================

            best_bid = bids[0][0]
            best_ask = asks[0][0]

            mid_price = (
                best_bid + best_ask
            ) / 2

            spread = (
                best_ask - best_bid
            )

            # =====================================
            # liquidity
            # =====================================

            bid_liquidity = sum(
                size for _, size in bids[:5]
            )

            ask_liquidity = sum(
                size for _, size in asks[:5]
            )

            total_liquidity = (
                bid_liquidity
                + ask_liquidity
            )

            imbalance = 0

            if total_liquidity > 0:

                imbalance = (
                    (
                        bid_liquidity
                        - ask_liquidity
                    )
                    /
                    total_liquidity
                )

            # =====================================
            # volatility
            # =====================================

            volatility = max(
                calculate_volatility(
                    best_bid,
                    best_ask,
                ),
                0.0001,
            )

            now = datetime.utcnow()

            # =====================================
            # update market state
            # =====================================

            market_state[
                exchange
            ] = {

                "bid": best_bid,
                "ask": best_ask,
                "mid": mid_price,
                "timestamp": now,

            }

            # =====================================
            # liquidity_snapshots
            # =====================================

            db.cursor.execute(
                """
                INSERT INTO liquidity_snapshots (

                    timestamp,
                    exchange,
                    symbol,
                    imbalance,
                    bid_liquidity,
                    ask_liquidity

                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (

                    now.isoformat(),
                    exchange,
                    SYMBOL,
                    imbalance,
                    bid_liquidity,
                    ask_liquidity,

                )
            )

            # =====================================
            # volatility_snapshots
            # =====================================

            db.cursor.execute(
                """
                INSERT INTO volatility_snapshots (

                    timestamp,
                    exchange,
                    symbol,
                    volatility

                )
                VALUES (?, ?, ?, ?)
                """,
                (

                    now.isoformat(),
                    exchange,
                    SYMBOL,
                    volatility,

                )
            )

            # =====================================
            # cross exchange analytics
            # =====================================

            for other_exchange in market_state:

                if other_exchange == exchange:
                    continue

                other = market_state[
                    other_exchange
                ]

                other_bid = other["bid"]
                other_ask = other["ask"]
                other_mid = other["mid"]

                # =================================
                # divergence
                # =================================

                divergence_pct = (
                    (
                        mid_price
                        - other_mid
                    )
                    /
                    other_mid
                ) * 100

                abs_divergence = abs(
                    divergence_pct
                )

                pair_key = (
                    f"{exchange}_"
                    f"{other_exchange}"
                )

                pair_tracker = tracker[
                    pair_key
                ]

                # =================================
                # ignore tiny noise
                # =================================

                if (
                    abs_divergence
                    <
                    MIN_DIVERGENCE_PCT
                ):

                    tracker[pair_key] = {
                        "first_seen": None,
                        "max_divergence": 0,
                        "max_spread": 0,
                    }

                    continue

                # =================================
                # initialize opportunity
                # =================================

                if (
                    pair_tracker[
                        "first_seen"
                    ] is None
                ):

                    pair_tracker[
                        "first_seen"
                    ] = now

                # =================================
                # max divergence
                # =================================

                pair_tracker[
                    "max_divergence"
                ] = max(
                    pair_tracker[
                        "max_divergence"
                    ],
                    abs_divergence,
                )

                duration_ms = int(
                    (
                        now
                        -
                        pair_tracker[
                            "first_seen"
                        ]
                    ).total_seconds()
                    * 1000
                )

                # =================================
                # throttling
                # =================================

                cache_key = (
                    exchange,
                    other_exchange,
                )

                last_ts = (
                    last_insert_time.get(
                        cache_key
                    )
                )

                if last_ts:

                    elapsed = (
                        now - last_ts
                    ).total_seconds()

                    if elapsed < 1:
                        continue

                last_insert_time[
                    cache_key
                ] = now

                # =================================
                # divergences table
                # =================================

                db.cursor.execute(
                    """
                    INSERT INTO divergences (

                        timestamp,
                        symbol,
                        exchange_a,
                        exchange_b,
                        divergence_pct,
                        duration_ms,
                        max_divergence

                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (

                        now.isoformat(),

                        SYMBOL,

                        exchange,
                        other_exchange,

                        divergence_pct,

                        duration_ms,

                        pair_tracker[
                            "max_divergence"
                        ],

                    )
                )

                # =================================
                # spread analytics
                # =================================

                buy_price = min(
                    best_ask,
                    other_ask,
                )

                sell_price = max(
                    best_bid,
                    other_bid,
                )

                gross_pct = (
                    (
                        sell_price
                        - buy_price
                    )
                    /
                    buy_price
                ) * 100

                slippage_pct = 0.005
                fees_pct = 0.01

                net_pct = (
                    gross_pct
                    - slippage_pct
                    - fees_pct
                )

                pair_tracker[
                    "max_spread"
                ] = max(
                    pair_tracker[
                        "max_spread"
                    ],
                    gross_pct,
                )

                # =================================
                # determine exchanges
                # =================================

                if best_ask < other_ask:

                    buy_exchange = exchange

                else:

                    buy_exchange = (
                        other_exchange
                    )

                if best_bid > other_bid:

                    sell_exchange = exchange

                else:

                    sell_exchange = (
                        other_exchange
                    )

                # =================================
                # spreads table
                # =================================

                db.cursor.execute(
                    """
                    INSERT INTO spreads (

                        timestamp,

                        buy_exchange,
                        sell_exchange,

                        buy_price,
                        sell_price,

                        gross_pct,
                        net_pct,

                        slippage_pct,

                        duration_ms,

                        max_spread

                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (

                        now.isoformat(),

                        buy_exchange,
                        sell_exchange,

                        buy_price,
                        sell_price,

                        gross_pct,
                        net_pct,

                        slippage_pct,

                        duration_ms,

                        pair_tracker[
                            "max_spread"
                        ],

                    )
                )

            # =====================================
            # cleanup stale opportunities
            # =====================================

            for key in list(
                tracker.keys()
            ):

                first_seen = tracker[
                    key
                ]["first_seen"]

                if first_seen is None:
                    continue

                age = (
                    now - first_seen
                ).total_seconds()

                if age > 300:

                    tracker[key] = {
                        "first_seen": None,
                        "max_divergence": 0,
                        "max_spread": 0,
                    }

            # =====================================
            # commit
            # =====================================

            db.conn.commit()

            # =====================================
            # throttled logging
            # =====================================

            current_state = (
                round(best_bid, 2),
                round(best_ask, 2),
            )

            previous_state = (
                last_state.get(exchange)
            )

            if current_state != previous_state:

                logger.info(
                    f"[{exchange}] "
                    f"Bid={best_bid:.2f} "
                    f"Ask={best_ask:.2f} "
                    f"Spread={spread:.4f} "
                    f"Imbalance={imbalance:.4f} "
                    f"Vol={volatility:.6f}"
                )

                last_state[
                    exchange
                ] = current_state

        except Exception as e:

            logger.exception(
                f"Processing error: {e}"
            )

        finally:

            queue.task_done()


# =========================================================
# exchange runner
# =========================================================

async def start_exchange(
    exchange,
):

    try:

        logger.info(
            f"Starting "
            f"{exchange.__class__.__name__}"
        )

        await exchange.connect()

    except Exception as e:

        logger.exception(
            f"Exchange crashed: {e}"
        )


# =========================================================
# main
# =========================================================

async def main():

    queue = asyncio.Queue()

    exchanges = [

        BinanceOrderBookClient(
            queue
        ),

        BybitOrderBookClient(
            queue
        ),

    ]

    tasks = [

        asyncio.create_task(
            process_orderbooks(queue)
        )

    ]

    tasks.extend(

        [

            asyncio.create_task(
                start_exchange(exchange)
            )

            for exchange in exchanges

        ]

    )

    await asyncio.gather(
        *tasks
    )


if __name__ == "__main__":

    asyncio.run(main())
