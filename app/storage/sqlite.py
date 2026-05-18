import sqlite3


class SQLiteStorage:

    def __init__(
        self,
        db_path="/home/vagrant/arbitrage_data/market_data.db",
    ):

        # ====================================
        # create connection FIRST
        # ====================================

        self.conn = sqlite3.connect(
            db_path,
            check_same_thread=False,
        )

        self.cursor = self.conn.cursor()

        # ====================================
        # sqlite optimizations
        # ====================================

        self.conn.execute(
            "PRAGMA journal_mode=WAL"
        )

        self.conn.execute(
            "PRAGMA synchronous=NORMAL"
        )

        self.conn.execute(
            "PRAGMA temp_store=MEMORY"
        )

        self.conn.execute(
            "PRAGMA cache_size=10000"
        )

        self.write_counter = 0

        self.create_tables()

    # ========================================
    # periodic buffered commit
    # ========================================

    def periodic_commit(self):

        self.write_counter += 1

        if self.write_counter >= 100:

            self.conn.commit()

            self.write_counter = 0

    # ========================================
    # create tables
    # ========================================

    def create_tables(self):

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS spreads (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                timestamp TEXT,

                buy_exchange TEXT,

                sell_exchange TEXT,

                buy_price REAL,

                sell_price REAL,

                gross_pct REAL,

                net_pct REAL,

                slippage_pct REAL,

                duration_ms INTEGER,

                max_spread REAL
            )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS divergences (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                timestamp TEXT,

                symbol TEXT,

                exchange_a TEXT,

                exchange_b TEXT,

                divergence_pct REAL,

                duration_ms INTEGER,

                max_divergence REAL
            )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS volatility_snapshots (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                timestamp TEXT,

                exchange TEXT,

                symbol TEXT,

                volatility REAL
            )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS liquidity_snapshots (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                timestamp TEXT,

                exchange TEXT,

                symbol TEXT,

                imbalance REAL,

                bid_liquidity REAL,

                ask_liquidity REAL
            )
            """
        )

        self.conn.commit()

    # ========================================
    # insert spread
    # ========================================

    def insert_spread(
        self,
        data,
    ):

        self.cursor.execute(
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
                data.get(
                    "timestamp"
                ),

                data.get(
                    "buy_exchange"
                ),

                data.get(
                    "sell_exchange"
                ),

                data.get(
                    "buy_price"
                ),

                data.get(
                    "sell_price"
                ),

                data.get(
                    "gross_pct"
                ),

                data.get(
                    "net_pct"
                ),

                data.get(
                    "slippage_pct"
                ),

                data.get(
                    "duration_ms"
                ),

                data.get(
                    "max_spread"
                ),
            ),
        )

        self.periodic_commit()

    # ========================================
    # insert divergence
    # ========================================

    def insert_divergence(
        self,
        data,
    ):

        self.cursor.execute(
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
                data.get(
                    "timestamp"
                ),

                data.get(
                    "symbol"
                ),

                data.get(
                    "exchange_a"
                ),

                data.get(
                    "exchange_b"
                ),

                data.get(
                    "divergence_pct"
                ),

                data.get(
                    "duration_ms"
                ),

                data.get(
                    "max_divergence"
                ),
            ),
        )

        self.periodic_commit()

    # ========================================
    # insert volatility
    # ========================================

    def insert_volatility_snapshot(
        self,
        data,
    ):

        self.cursor.execute(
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
                data.get(
                    "timestamp"
                ),

                data.get(
                    "exchange"
                ),

                data.get(
                    "symbol"
                ),

                data.get(
                    "volatility"
                ),
            ),
        )

        self.periodic_commit()

    # ========================================
    # insert liquidity
    # ========================================

    def insert_liquidity_snapshot(
        self,
        data,
    ):

        self.cursor.execute(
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
                data.get(
                    "timestamp"
                ),

                data.get(
                    "exchange"
                ),

                data.get(
                    "symbol"
                ),

                data.get(
                    "imbalance"
                ),

                data.get(
                    "bid_liquidity"
                ),

                data.get(
                    "ask_liquidity"
                ),
            ),
        )

        self.periodic_commit()

    # ========================================
    # close
    # ========================================

    def close(self):

        self.conn.commit()

        self.conn.close()
