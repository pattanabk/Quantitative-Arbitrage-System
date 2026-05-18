
import pandas as pd

def calculate_spread_metrics(df: pd.DataFrame):
    df = df.copy()

    df["spread"] = df["bybit"] - df["binance"]

    df["spread_bps"] = (
        df["spread"] / (
            (df["bybit"] + df["binance"]) / 2
        )
    ) * 10000

    rolling_mean = df["spread"].rolling(2).mean()
    rolling_std = df["spread"].rolling(2).std()

    df["zscore"] = (
        (df["spread"] - rolling_mean) / rolling_std
    )

    return df
