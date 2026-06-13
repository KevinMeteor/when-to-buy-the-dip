"""
recovery table
把 recovery table 轉成摘要統計
"""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd


def recovery_statistics(
    recovery_df: pd.DataFrame,
    group_cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Summarize recovery outcomes by threshold or other grouping columns.

    Parameters
    ----------
    recovery_df : pd.DataFrame
        Must contain:
        - recovered
        - recovery_days
    group_cols : list[str] | None
        Default:
        ['threshold'] if threshold exists else None

    Returns
    -------
    pd.DataFrame
        Summary table with:
        - n_events
        - recovery_rate
        - mean_recovery_days
        - median_recovery_days
        - p25_recovery_days
        - p75_recovery_days
        - min_recovery_days
        - max_recovery_days
    """
    required = ["recovered", "recovery_days"]
    missing = [c for c in required if c not in recovery_df.columns]
    if missing:
        raise ValueError(f"Missing required columns in recovery_df: {missing}")

    if group_cols is None:
        group_cols = ["threshold"] if "threshold" in recovery_df.columns else []

    work = recovery_df.copy()

    if len(group_cols) == 0:
        groups = [((), work)]
    else:
        groups = list(work.groupby(group_cols, dropna=False))

    rows = []

    for keys, grp in groups:
        if not isinstance(keys, tuple):
            keys = (keys,)

        recovered_mask = grp["recovered"].fillna(False).astype(bool)
        recovered_days = grp.loc[recovered_mask, "recovery_days"].dropna()

        row = {}
        for col, key in zip(group_cols, keys):
            row[col] = key

        row["n_events"] = int(len(grp))
        row["recovery_rate"] = float(recovered_mask.mean()) if len(grp) > 0 else np.nan

        if len(recovered_days) == 0:
            row.update(
                {
                    "n_recovered": 0,
                    "mean_recovery_days": np.nan,
                    "median_recovery_days": np.nan,
                    "min_recovery_days": np.nan,
                    "max_recovery_days": np.nan,
                    "p25_recovery_days": np.nan,
                    "p75_recovery_days": np.nan,
                }
            )
        else:
            row.update(
                {
                    "n_recovered": int(len(recovered_days)),
                    "mean_recovery_days": float(recovered_days.mean()),
                    "median_recovery_days": float(recovered_days.median()),
                    "min_recovery_days": float(recovered_days.min()),
                    "max_recovery_days": float(recovered_days.max()),
                    "p25_recovery_days": float(recovered_days.quantile(0.25)),
                    "p75_recovery_days": float(recovered_days.quantile(0.75)),
                }
            )

        rows.append(row)

    out = pd.DataFrame(rows)

    sort_cols = [c for c in ["threshold"] if c in out.columns]
    if sort_cols:
        out = out.sort_values(sort_cols).reset_index(drop=True)

    return out


def recovery_rate_within_horizon(
    recovery_df: pd.DataFrame,
    horizons: Iterable[int] = (20, 60, 120, 252, 504),
    group_cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Compute probability of recovery within selected horizons.

    Example:
    - recovered within 20 days
    - recovered within 60 days
    - recovered within 252 days

    Returns
    -------
    pd.DataFrame
        Long-format:
        group cols + horizon + recovery_rate_within
    """
    required = ["recovered", "recovery_days"]
    missing = [c for c in required if c not in recovery_df.columns]
    if missing:
        raise ValueError(f"Missing required columns in recovery_df: {missing}")

    horizons = list(horizons)
    if any(h <= 0 for h in horizons):
        raise ValueError("All horizons must be positive integers.")

    if group_cols is None:
        group_cols = ["threshold"] if "threshold" in recovery_df.columns else []

    work = recovery_df.copy()

    if len(group_cols) == 0:
        groups = [((), work)]
    else:
        groups = list(work.groupby(group_cols, dropna=False))

    rows = []

    for keys, grp in groups:
        if not isinstance(keys, tuple):
            keys = (keys,)

        for h in horizons:
            recovered_within = (
                grp["recovered"].fillna(False)
                & grp["recovery_days"].notna()
                & (grp["recovery_days"] <= h)
            )

            row = {}
            for col, key in zip(group_cols, keys):
                row[col] = key

            row["horizon"] = int(h)
            row["n_events"] = int(len(grp))
            row["recovery_rate_within"] = float(recovered_within.mean()) if len(grp) > 0 else np.nan

            rows.append(row)

    out = pd.DataFrame(rows)

    sort_cols = [c for c in ["threshold", "horizon"] if c in out.columns]
    if sort_cols:
        out = out.sort_values(sort_cols).reset_index(drop=True)

    return out


def build_recovery_vs_depth_table(
    recovery_df: pd.DataFrame,
    drawdown_col: str = "drawdown",
    recovered_col: str = "recovered",
    bins: list[float] | None = None,
) -> pd.DataFrame:
    """
    Optional helper: summarize recovery by realized event drawdown depth.

    Useful when you want to bucket actual event drawdown rather than threshold.
    """
    if drawdown_col not in recovery_df.columns:
        raise ValueError(f"'{drawdown_col}' not found in recovery_df.")
    if recovered_col not in recovery_df.columns:
        raise ValueError(f"'{recovered_col}' not found in recovery_df.")

    df = recovery_df.copy()

    if bins is None:
        bins = [-1.0, -0.20, -0.15, -0.10, -0.05, 0.0]

    labels = []
    for i in range(len(bins) - 1):
        labels.append(f"({bins[i]:.0%}, {bins[i+1]:.0%}]")

    df["drawdown_bucket"] = pd.cut(
        df[drawdown_col],
        bins=bins,
        labels=labels,
        include_lowest=True,
        right=True,
    )

    out = (
        df.groupby("drawdown_bucket", dropna=False)
        .agg(
            n_events=(recovered_col, "size"),
            recovery_rate=(recovered_col, "mean"),
            mean_recovery_days=("recovery_days", "mean"),
            median_recovery_days=("recovery_days", "median"),
        )
        .reset_index()
    )

    return out