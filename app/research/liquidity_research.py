import sqlite3

from statistics import mean


class LiquidityResearch:
    def __init__(
        self,
        db_path="app/market_data.db",
    ):
        self.conn = sqlite3.connect(
            db_path
        )

    def average_imbalance(self):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT imbalance
        FROM liquidity_snapshots
        """)

        rows = cursor.fetchall()

        values = [
            r[0]
            for r in rows
        ]

        if not values:
            return 0

        return round(
            mean(values),
            6,
        )

    def largest_imbalances(
        self,
        limit=20,
    ):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT
            timestamp,
            exchange,
            symbol,
            imbalance
        FROM liquidity_snapshots
        ORDER BY ABS(imbalance) DESC
        LIMIT ?
        """, (limit,))

        return cursor.fetchall()
