import sqlite3

import pandas as pd


class RegimeAnalytics:

    def __init__(self):

        self.conn = sqlite3.connect(
            "/home/vagrant/arbitrage_data/market_data.db",
            check_same_thread=False,
        )

    # =====================================
    # volatility regimes
    # =====================================

    def volatility_regimes(self):

        df = pd.read_sql_query(
            """
            SELECT *
            FROM volatility_snapshots
            """,
            self.conn,
        )

        if df.empty:

            return {}

        high = df[
            df["volatility"] > 1
        ]

        medium = df[
            (
                df["volatility"] > 0.3
            )
            &
            (
                df["volatility"] <= 1
            )
        ]

        low = df[
            df["volatility"] <= 0.3
        ]

        return {

            "high_volatility":
                len(high),

            "medium_volatility":
                len(medium),

            "low_volatility":
                len(low),
        }

    # =====================================
    # imbalance regimes
    # =====================================

    def imbalance_regimes(self):

        df = pd.read_sql_query(
            """
            SELECT *
            FROM liquidity_snapshots
            """,
            self.conn,
        )

        if df.empty:

            return {}

        strong = df[
            abs(
                df["imbalance"]
            ) > 0.4
        ]

        medium = df[
            (
                abs(
                    df["imbalance"]
                ) > 0.15
            )
            &
            (
                abs(
                    df["imbalance"]
                ) <= 0.4
            )
        ]

        balanced = df[
            abs(
                df["imbalance"]
            ) <= 0.15
        ]

        return {

            "strong_imbalance":
                len(strong),

            "medium_imbalance":
                len(medium),

            "balanced":
                len(balanced),
        }
