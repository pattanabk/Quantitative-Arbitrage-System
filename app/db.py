import sqlite3
from datetime import datetime


DB_PATH = (
    "/home/vagrant/arbitrage_data/"
    "market_data.db"
)


class DatabaseManager:

    def __init__(self):

        self.conn = sqlite3.connect(
            DB_PATH,
            check_same_thread=False,
        )

        self.cursor = self.conn.cursor()

        self.create_tables()

    def create_tables(self):

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS
            liquidity_snapshots (

                timestamp TEXT,
                exchange TEXT,

                best_bid REAL,
                best_ask REAL,

                spread REAL,

                bid_liquidity REAL,
                ask_liquidity REAL
            )
            """
        )

        self.conn.commit()

    def insert_liquidity_snapshot(
        self,
        exchange,
        best_bid,
        best_ask,
        spread,
        bid_liq,
        ask_liq,
    ):

        self.cursor.execute(
            """
            INSERT INTO
            liquidity_snapshots
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.utcnow().isoformat(),
                exchange,
                best_bid,
                best_ask,
                spread,
                bid_liq,
                ask_liq,
            )
        )

        self.conn.commit()
