class DivergenceRepository:
    def __init__(self, db):
        self.db = db

    def top_divergences(
        self,
        limit=20,
    ):
        cursor = self.db.conn.cursor()

        cursor.execute("""
        SELECT
            timestamp,
            buy_exchange,
            sell_exchange,
            net_pct
        FROM spreads
        ORDER BY ABS(net_pct) DESC
        LIMIT ?
        """, (limit,))

        return cursor.fetchall()

    def average_divergence(self):
        cursor = self.db.conn.cursor()

        cursor.execute("""
        SELECT AVG(ABS(net_pct))
        FROM spreads
        """)

        return cursor.fetchone()[0]
