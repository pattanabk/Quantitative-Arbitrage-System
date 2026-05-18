import sqlite3

from statistics import mean


class DivergenceResearch:
    def __init__(
        self,
        db_path="app/market_data.db",
    ):
        self.conn = sqlite3.connect(
            db_path
        )

    def largest_divergences(
        self,
        limit=20,
    ):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT
            timestamp,
            symbol,
            exchange_a,
            exchange_b,
            divergence_pct,
            duration_ms
        FROM divergences
        ORDER BY ABS(divergence_pct) DESC
        LIMIT ?
        """, (limit,))

        return cursor.fetchall()

    def average_divergence(self):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT divergence_pct
        FROM divergences
        """)

        rows = cursor.fetchall()

        values = [
            abs(r[0])
            for r in rows
        ]

        if not values:
            return 0

        return round(
            mean(values),
            6,
        )

    def longest_persistence(
        self,
        limit=10,
    ):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT
            timestamp,
            symbol,
            exchange_a,
            exchange_b,
            duration_ms,
            max_divergence
        FROM divergences
        ORDER BY duration_ms DESC
        LIMIT ?
        """, (limit,))

        return cursor.fetchall()
