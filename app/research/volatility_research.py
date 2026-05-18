import sqlite3

from statistics import mean


class VolatilityResearch:
    def __init__(
        self,
        db_path="app/market_data.db",
    ):
        self.conn = sqlite3.connect(
            db_path
        )

    def average_volatility(self):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT volatility
        FROM volatility_snapshots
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

    def highest_volatility(
        self,
        limit=20,
    ):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT
            timestamp,
            exchange,
            symbol,
            volatility
        FROM volatility_snapshots
        ORDER BY volatility DESC
        LIMIT ?
        """, (limit,))

        return cursor.fetchall()
