"""
Clean and preprocess price data for analysis and modeling. This includes:
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def standardize_price_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize column names to lowercase and common naming conventions.
    """
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]

    rename_map = {
        "adj close": "adj_close",
        "adjclose": "adj_close",
    }
    df = df.rename(columns=rename_map)

    return df


# def clean_price_data(df: pd.DataFrame) -> pd.DataFrame:
#     """
#     Clean raw price data:
#     - standardize column names
#     - parse dates
#     - sort by date
#     - drop duplicated dates
#     - drop rows with missing essential fields
#     """
#     df = standardize_price_columns(df).copy()

#     if "date" not in df.columns:
#         raise ValueError("Input DataFrame must contain a 'date' column.")

#     df["date"] = pd.to_datetime(df["date"], errors="coerce")
#     df = df.dropna(subset=["date"])

#     required_cols = ["open", "high", "low", "close", "volume"]
#     missing = [col for col in required_cols if col not in df.columns]
#     if missing:
#         raise ValueError(f"Missing required columns: {missing}")

#     df = df.sort_values("date")
#     df = df.drop_duplicates(subset=["date"], keep="last")

#     # Coerce numeric fields
#     num_cols = [c for c in ["open", "high", "low",
#                             "close", "adj_close", "volume"] if c in df.columns]
#     for col in num_cols:
#         df[col] = pd.to_numeric(df[col], errors="coerce")

#     df = df.dropna(subset=["open", "high", "low", "close", "volume"])

#     if "adj_close" not in df.columns:
#         df["adj_close"] = df["close"]

#     df = df.reset_index(drop=True)
#     return df


def clean_price_data(
    df: pd.DataFrame,
    max_daily_move: float | None = 0.20,
    verbose: bool = True,
) -> pd.DataFrame:
    """
    Clean raw price data.

    Cleaning steps
    --------------
    - standardize column names
    - parse dates
    - sort by date
    - drop duplicated dates
    - coerce numeric fields
    - drop rows with missing essential fields
    - create adj_close if missing
    - remove abnormal one-day price jumps

    Parameters
    ----------
    df : pd.DataFrame
        Raw price data.

    max_daily_move : float or None, default 0.20
        If not None, rows with abs(close.pct_change()) greater than this value
        are treated as abnormal observations and removed.

        For broad ETFs such as 0050.TW, a one-day move larger than 20% is
        usually more likely to be a vendor-side adjustment issue than a true
        market movement.

    verbose : bool, default True
        Whether to print the number of removed abnormal rows.
    """
    df = standardize_price_columns(df).copy()

    if "date" not in df.columns:
        raise ValueError("Input DataFrame must contain a 'date' column.")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    required_cols = ["open", "high", "low", "close", "volume"]
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.sort_values("date")
    df = df.drop_duplicates(subset=["date"], keep="last")

    num_cols = [
        c for c in ["open", "high", "low", "close", "adj_close", "volume"]
        if c in df.columns
    ]

    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["open", "high", "low", "close", "volume"])

    if "adj_close" not in df.columns:
        df["adj_close"] = df["close"]

    if max_daily_move is not None: # Remove rows with abnormal one-day price jumps
        df = df.sort_values("date").copy()
        df["_daily_return_check"] = df["close"].pct_change()

        bad_mask = df["_daily_return_check"].abs() > max_daily_move

        if verbose and bad_mask.any():
            bad_rows = df.loc[
                bad_mask,
                ["date", "close", "_daily_return_check"]
            ]

            print(
                f"[clean_price_data] Removed {bad_mask.sum()} abnormal rows "
                f"with abs(daily_return) > {max_daily_move:.0%}."
            )
            print(bad_rows)

        df = df.loc[~bad_mask].copy()
        df = df.drop(columns=["_daily_return_check"])

    df = df.reset_index(drop=True)

    return df


def add_returns(
    df: pd.DataFrame,
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Add simple return and log return columns.

    New columns
    -----------
    ret : simple daily return
    log_ret : daily log return
    """
    df = df.copy()

    if price_col not in df.columns:
        raise ValueError(f"price_col '{price_col}' not found in DataFrame.")

    price = pd.to_numeric(df[price_col], errors="coerce")
    if (price <= 0).any():
        raise ValueError(f"Column '{price_col}' contains non-positive values.")

    df["ret"] = price.pct_change()
    df["log_ret"] = np.log(price / price.shift(1))

    return df


def add_basic_time_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add optional calendar features for later analysis.
    """
    df = df.copy()
    if "date" not in df.columns:
        raise ValueError("Input DataFrame must contain a 'date' column.")

    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    df["weekday"] = df["date"].dt.weekday

    return df
