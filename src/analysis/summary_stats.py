"""
Statistic tools

"""

from __future__ import annotations

import numpy as np
import pandas as pd


def win_rate(x: pd.Series | np.ndarray) -> float:
    """
    Fraction of observations greater than 0.
    """
    s = pd.Series(x).dropna()
    if len(s) == 0:
        return np.nan
    return float((s > 0).mean())


def loss_rate(x: pd.Series | np.ndarray) -> float:
    """
    Fraction of observations less than 0.
    """
    s = pd.Series(x).dropna()
    if len(s) == 0:
        return np.nan
    return float((s < 0).mean())


def summarize_distribution(x: pd.Series | np.ndarray) -> dict:
    """
    Return common summary statistics for a numeric distribution.
    """
    s = pd.Series(x).dropna()

    if len(s) == 0:
        return {
            "n": 0,
            "mean": np.nan,
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
            "p10": np.nan,
            "p25": np.nan,
            "p75": np.nan,
            "p90": np.nan,
            "win_rate": np.nan,
            "loss_rate": np.nan,
        }

    return {
        "n": int(len(s)),
        "mean": float(s.mean()),
        "median": float(s.median()),
        "std": float(s.std(ddof=1)) if len(s) > 1 else 0.0,
        "min": float(s.min()),
        "max": float(s.max()),
        "p10": float(s.quantile(0.10)),
        "p25": float(s.quantile(0.25)),
        "p75": float(s.quantile(0.75)),
        "p90": float(s.quantile(0.90)),
        "win_rate": win_rate(s),
        "loss_rate": loss_rate(s),
    }
