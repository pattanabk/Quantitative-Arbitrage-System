import sqlite3

import pandas as pd


class LeadLagResearch:

    def __init__(self):

        self.db_path = (
            "/home/vagrant/"
            "arbitrage_data/"
            "market_data.db"
        )

        self.conn = sqlite3.connect(
            self.db_path,
            check_same_thread=False,
        )

    # ===================================
    # divergence dataframe
    # ===================================

    def divergence_dataframe(self):

        return pd.read_sql_query(
            """
            SELECT *
            FROM divergences
            ORDER BY timestamp ASC
            """,
            self.conn,
        )

    # ===================================
    # average persistence
    # ===================================

    def average_persistence(self):

        df = self.divergence_dataframe()

        if df.empty:
            return 0

        return round(
            df["duration_ms"].mean(),
            2,
        )

    # ===================================
    # max divergence
    # ===================================

    def max_divergence(self):

        df = self.divergence_dataframe()

        if df.empty:
            return 0

        return round(
            df["divergence_pct"].max(),
            6,
        )

    # ===================================
    # venue leaderboard
    # ===================================

    def venue_leaderboard(self):

        df = self.divergence_dataframe()

        if df.empty:
            return []

        grouped = (
            df.groupby(
                [
                    "exchange_a",
                    "exchange_b",
                ]
            )
            .agg({
                "divergence_pct": [
                    "mean",
                    "max",
                ],
                "duration_ms": [
                    "mean",
                    "max",
                ],
            })
            .reset_index()
        )

        leaderboard = []

        for _, row in grouped.iterrows():

            leaderboard.append({

                "exchange_a":
                    row[
                        ("exchange_a", "")
                    ],

                "exchange_b":
                    row[
                        ("exchange_b", "")
                    ],

                "avg_divergence":
                    round(
                        row[
                            (
                                "divergence_pct",
                                "mean",
                            )
                        ],
                        6,
                    ),

                "max_divergence":
                    round(
                        row[
                            (
                                "divergence_pct",
                                "max",
                            )
                        ],
                        6,
                    ),

                "avg_duration_ms":
                    round(
                        row[
                            (
                                "duration_ms",
                                "mean",
                            )
                        ],
                        2,
                    ),

                "max_duration_ms":
                    int(
                        row[
                            (
                                "duration_ms",
                                "max",
                            )
                        ]
                    ),
            })

        return leaderboard
