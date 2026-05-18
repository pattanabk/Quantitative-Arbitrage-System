from app.storage.sqlite import (
    SQLiteStorage,
)


class ResearchAnalytics:
    def __init__(self):
        self.db = SQLiteStorage()

    def best_spreads(
        self,
        limit=20,
    ):
        cursor = self.db.conn.cursor()

        cursor.execute("""
        SELECT
            timestamp,
            buy_exchange,
            sell_exchange,
            gross_pct,
            net_pct
        FROM spreads
        ORDER BY net_pct DESC
        LIMIT ?
        """, (limit,))

        return cursor.fetchall()

    def average_spread(self):
        cursor = self.db.conn.cursor()

        cursor.execute("""
        SELECT AVG(net_pct)
        FROM spreads
        """)

        return cursor.fetchone()[0]

    def exchange_rankings(self):
        cursor = self.db.conn.cursor()

        cursor.execute("""
        SELECT
            buy_exchange,
            sell_exchange,
            AVG(net_pct)
        FROM spreads
        GROUP BY
            buy_exchange,
            sell_exchange
        """)

        return cursor.fetchall()

    def profitable_count(self):
        cursor = self.db.conn.cursor()

        cursor.execute("""
        SELECT COUNT(*)
        FROM spreads
        WHERE net_pct > 0
        """)

        return cursor.fetchone()[0]
