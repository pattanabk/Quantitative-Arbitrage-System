
import pandas as pd
from pathlib import Path

def save_parquet(df, filename):
    Path("data/parquet").mkdir(
        parents=True,
        exist_ok=True
    )

    path = f"data/parquet/{filename}.parquet"

    df.to_parquet(path)

    return path
