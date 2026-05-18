import sqlite3


class VenueEfficiencyResearch:
    def __init__(
        self,
        db_path="app/market_data.db",
    ):
        self.conn = sqlite3.connect(
            db_path
        )

    def venue_spread_stats(self):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT
            buy_exchange,
            AVG(net_pct),
            MAX(net_pct),
            MIN(net_pct),
            COUNT(*)
        FROM spreads
        GROUP BY buy_exchange
        """)

        return cursor.fetchall()

    def venue_divergence_stats(self):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT
            exchange_a,
            exchange_b,
            AVG(ABS(divergence_pct)),
            MAX(duration_ms),
            AVG(duration_ms)
        FROM divergences
        GROUP BY exchange_a, exchange_b
        """)

        return cursor.fetchall()
