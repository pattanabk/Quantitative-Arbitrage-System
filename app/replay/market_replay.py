import sqlite3
import time

from rich import print


class MarketReplay:
    def __init__(
        self,
        db_path="app/market_data.db",
    ):
        self.conn = sqlite3.connect(
            db_path,
            check_same_thread=False,
        )

    def replay_divergences(
        self,
        speed=0.1,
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
        ORDER BY timestamp ASC
        """)

        rows = cursor.fetchall()

        for row in rows:
            print({
                "timestamp":
                    row[0],

                "symbol":
                    row[1],

                "exchange_a":
                    row[2],

                "exchange_b":
                    row[3],

                "divergence_pct":
                    row[4],

                "duration_ms":
                    row[5],
            })

            time.sleep(speed)
