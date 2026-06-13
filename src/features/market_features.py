"""
Market feature engineering functions for financial data analysis.
Includes:
- Momentum features
- Distance to moving averages   
"""


from __future__ import annotations
import pandas as pd


def add_momentum_features(
    df: pd.DataFrame,
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Add simple momentum features based on price changes,
    e.g., 5d / 20d / 60d momentum.
    """
    if price_col not in df.columns:
        raise ValueError(f"'{price_col}' not found in DataFrame.")

    out = df.copy()

    out["mom_5d"] = out[price_col] / out[price_col].shift(5) - 1.0
    out["mom_20d"] = out[price_col] / out[price_col].shift(20) - 1.0
    out["mom_60d"] = out[price_col] / out[price_col].shift(60) - 1.0

    return out


def add_distance_to_ma(
    df: pd.DataFrame,
    price_col: str = "close",
    ma20_col: str = "ma20",
    ma200_col: str = "ma200",
) -> pd.DataFrame:
    """
    Add distance-to-moving-average features,
    e.g., close-to-ma gaps.
    """
    required = [price_col, ma20_col, ma200_col]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    out = df.copy()

    out["ma20_gap"] = out[price_col] / out[ma20_col] - 1.0
    out["ma200_gap"] = out[price_col] / out[ma200_col] - 1.0

    return out
