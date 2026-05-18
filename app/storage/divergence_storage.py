class DivergenceStorage:
    def __init__(self, db):
        self.db = db

        cursor = self.db.conn.cursor()

        cursor.execute("""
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
        """)

        self.db.conn.commit()

    def insert(
        self,
        data,
    ):
        cursor = self.db.conn.cursor()

        cursor.execute("""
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
        """, (
            data["timestamp"],
            data["symbol"],
            data["exchange_a"],
            data["exchange_b"],
            data["divergence_pct"],
            data["duration_ms"],
            data["max_divergence"],
        ))

        self.db.conn.commit()
