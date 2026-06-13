"""

Compute drawdown features for financial time series data, including 
- rolling peak
- drawdown
- drawdown duration
- new peak flag


"""
from __future__ import annotations

import numpy as np
import pandas as pd


def compute_drawdown(
    df: pd.DataFrame,
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Compute drawdown relative to "all-time" cumulative peak.

    drawdown = price / rolling_peak - 1

    New columns
    -----------
    rolling_peak
    drawdown
    is_new_high
    """
    df = df.copy()

    if price_col not in df.columns:
        raise ValueError(f"price_col '{price_col}' not found in DataFrame.")

    price = pd.to_numeric(df[price_col], errors="coerce")
    if price.isna().any():
        raise ValueError(
            f"Column '{price_col}' contains missing or non-numeric values.")
    if (price <= 0).any():
        raise ValueError(f"Column '{price_col}' contains non-positive values.")

    rolling_peak = price.cummax()
    drawdown = price / rolling_peak - 1.0

    df["rolling_peak"] = rolling_peak
    df["drawdown"] = drawdown
    df["is_new_high"] = (price == rolling_peak).astype(int)

    return df


def compute_rolling_drawdown(
    df: pd.DataFrame,
    window: int = 252,  # one year of trading days
    min_periods: int = 20,  # require at least 20 days to compute a peak
    price_col: str = "close",
    peak_col_name: str = "rolling_peak",
    drawdown_col_name: str = "drawdown",
) -> pd.DataFrame:
    """
    Compute drawdown relative to rolling peak over the past `window` trading days.

    drawdown = price / rolling_peak(window) - 1

    Parameters
    ----------
    df : pd.DataFrame
    window : int
        Rolling lookback window, e.g. 252 trading days
    min_periods : int
        Minimum periods for rolling max
    price_col : str
        Price column
    peak_col_name : str
        Name of rolling peak output column
    drawdown_col_name : str
        Name of rolling drawdown output column

    Returns
    -------
    pd.DataFrame
        Original df plus rolling peak and rolling drawdown
    """

    df = df.copy()

    if price_col not in df.columns:
        raise ValueError(f"price_col '{price_col}' not found in DataFrame.")
    if window <= 0:
        raise ValueError("window must be a positive integer.")
    if min_periods <= 0:
        raise ValueError("min_period must be a positive integer.")

    price = pd.to_numeric(df[price_col], errors='coerce')

    if price.isna().any():
        raise ValueError(
            f"Column '{price_col}' contains missing or non-numeric values.")
    if (price <= 0).any():
        raise ValueError(f"Column '{price_col}' contains non-positive values.")

    rolling_peak = price.rolling(window=window, min_periods=min_periods).max()
    drawdown = price / rolling_peak - 1.0

    df[peak_col_name] = rolling_peak
    df[drawdown_col_name] = drawdown

    return df


def compute_drawdown_duration(
    df: pd.DataFrame,
    drawdown_col: str = "drawdown",
    duration_col_name: str = "underwater_days",
) -> pd.DataFrame:
    """
    Count consecutive underwater days.

    underwater_days = 0 when drawdown == 0
    otherwise increments until drawdown returns to 0.

    Works for either all-time or rolling drawdown columns.
    """
    df = df.copy()

    if drawdown_col not in df.columns:
        raise ValueError(
            f"drawdown_col '{drawdown_col}' not found in DataFrame.")

    underwater_days = []
    counter = 0

    for dd in df[drawdown_col]:
        if pd.isna(dd):
            underwater_days.append(np.nan)
            continue

        if dd == 0:
            counter = 0
        else:
            counter += 1

        underwater_days.append(counter)

    df[duration_col_name] = underwater_days
    return df


def add_drawdown_state_columns(
    df: pd.DataFrame,
    drawdown_col: str = "drawdown",
) -> pd.DataFrame:
    """
    Add helper state columns for later event analysis.

    New columns
    -----------
    in_drawdown : 1 if drawdown < 0 else 0
    deep_drawdown_5 : 1 if drawdown <= -5%
    deep_drawdown_10 : 1 if drawdown <= -10%
    deep_drawdown_15 : 1 if drawdown <= -15%
    deep_drawdown_20 : 1 if drawdown <= -20%
    """
    df = df.copy()

    if drawdown_col not in df.columns:
        raise ValueError(
            f"drawdown_col '{drawdown_col}' not found in DataFrame.")

    dd = df[drawdown_col]

    df["in_drawdown"] = (dd < 0).astype(int)
    df["deep_drawdown_5"] = (dd <= -0.05).astype(int)
    df["deep_drawdown_10"] = (dd <= -0.10).astype(int)
    df["deep_drawdown_15"] = (dd <= -0.15).astype(int)
    df["deep_drawdown_20"] = (dd <= -0.20).astype(int)

    return df
