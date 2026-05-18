import pandas as pd
import plotly.express as px


class DashboardCharts:
    @staticmethod
    def divergence_chart(df):
        return px.line(
            df,
            x="timestamp",
            y="divergence_pct",
            color="exchange_a",
            title="Divergence History",
        )

    @staticmethod
    def volatility_chart(df):
        return px.line(
            df,
            x="timestamp",
            y="volatility",
            color="exchange",
            title="Volatility Tracking",
        )

    @staticmethod
    def liquidity_chart(df):
        return px.line(
            df,
            x="timestamp",
            y="imbalance",
            color="exchange",
            title="Liquidity Imbalance",
        )
