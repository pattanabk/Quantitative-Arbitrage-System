import sqlite3

import pandas as pd


class PredictiveSignalsResearch:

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

    # ====================================
    # liquidity vs divergence
    # ====================================

    def liquidity_vs_divergence(self):

        liq = pd.read_sql_query(
            """
            SELECT *
            FROM liquidity_snapshots
            """,
            self.conn,
        )

        div = pd.read_sql_query(
            """
            SELECT *
            FROM divergences
            """,
            self.conn,
        )

        if liq.empty or div.empty:

            return {
                "correlation": 0,
            }

        liq["timestamp"] = pd.to_datetime(
            liq["timestamp"]
        )

        div["timestamp"] = pd.to_datetime(
            div["timestamp"]
        )

        merged = pd.merge_asof(

            div.sort_values(
                "timestamp"
            ),

            liq.sort_values(
                "timestamp"
            ),

            on="timestamp",

            direction="nearest",
        )

        if merged.empty:

            return {
                "correlation": 0,
            }

        correlation = (
            merged[
                "imbalance"
            ].corr(
                merged[
                    "divergence_pct"
                ]
            )
        )

        if pd.isna(correlation):

            correlation = 0

        return {

            "correlation":
                round(
                    correlation,
                    6,
                )
        }

    # ====================================
    # volatility regimes
    # ====================================

    def volatility_regimes(self):

        vol = pd.read_sql_query(
            """
            SELECT *
            FROM volatility_snapshots
            """,
            self.conn,
        )

        if vol.empty:

            return {}

        high = vol[
            vol["volatility"] > 1
        ]

        medium = vol[
            (
                vol["volatility"] > 0.3
            )
            &
            (
                vol["volatility"] <= 1
            )
        ]

        low = vol[
            vol["volatility"] <= 0.3
        ]

        return {

            "high_volatility":
                len(high),

            "medium_volatility":
                len(medium),

            "low_volatility":
                len(low),
        }

    # ====================================
    # imbalance regimes
    # ====================================

    def imbalance_regimes(self):

        liq = pd.read_sql_query(
            """
            SELECT *
            FROM liquidity_snapshots
            """,
            self.conn,
        )

        if liq.empty:

            return {}

        strong = liq[
            abs(
                liq["imbalance"]
            ) > 0.4
        ]

        medium = liq[
            (
                abs(
                    liq["imbalance"]
                ) > 0.15
            )
            &
            (
                abs(
                    liq["imbalance"]
                ) <= 0.4
            )
        ]

        balanced = liq[
            abs(
                liq["imbalance"]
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
