"""
Event study analysis functions for financial data. This includes:
- Summarizing forward returns after shock events
- Comparing event returns to baseline distributions
- Preparing data for heatmaps and path analysis
- Computing average event paths around shock dates

"""


from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd

from src.analysis.summary_stats import summarize_distribution
from src.shock.event_windows import compute_baseline_forward_returns


def summarize_event_returns(
    fwd_returns: pd.DataFrame,
    group_cols: list[str] | None = None,
    value_col: str = "forward_return",
) -> pd.DataFrame:
    """
    Summarize forward returns after shock events.

    Parameters
    ----------
    fwd_returns : pd.DataFrame
        Expected columns include:
        ['event_date', 'horizon', 'forward_return']
        and optionally 'threshold'
    group_cols : list[str] | None
        Grouping columns. Default:
        ['threshold', 'horizon'] if threshold exists, else ['horizon']
    value_col : str
        Column containing forward returns

    Returns
    -------
    pd.DataFrame
        Summary table with distribution stats.
    """
    if value_col not in fwd_returns.columns:
        raise ValueError(f"'{value_col}' not found in fwd_returns.")

    if group_cols is None:
        if "threshold" in fwd_returns.columns:
            group_cols = ["threshold", "horizon"]
        else:
            group_cols = ["horizon"]

    missing = [c for c in group_cols if c not in fwd_returns.columns]
    if missing:
        raise ValueError(f"Missing grouping columns in fwd_returns: {missing}")

    records = []

    grouped = fwd_returns.groupby(group_cols, dropna=False)
    for keys, grp in grouped:
        if not isinstance(keys, tuple):
            keys = (keys,)

        summary = summarize_distribution(grp[value_col])

        row = {col: key for col, key in zip(group_cols, keys)}
        row.update(
            {
                "n_events": summary["n"],
                "mean_return": summary["mean"],
                "median_return": summary["median"],
                "std_return": summary["std"],
                "min_return": summary["min"],
                "max_return": summary["max"],
                "p10_return": summary["p10"],
                "p25_return": summary["p25"],
                "p75_return": summary["p75"],
                "p90_return": summary["p90"],
                "win_rate": summary["win_rate"],
                "loss_rate": summary["loss_rate"],
            }
        )
        records.append(row)

    out = pd.DataFrame(records)

    sort_cols = [c for c in ["threshold", "horizon"] if c in out.columns]
    if sort_cols:
        out = out.sort_values(sort_cols).reset_index(drop=True)

    return out


def summarize_event_returns_by_event(
    fwd_returns: pd.DataFrame,
    value_col: str = "forward_return",
) -> pd.DataFrame:
    """
    Pivot event forward returns into wide format:
    one row per event, one column per horizon.
    Useful for manual inspection / case studies.
    """
    required = ["event_date", "horizon", value_col]
    missing = [c for c in required if c not in fwd_returns.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    index_cols = ["event_date"]
    for c in ["threshold", "drawdown", "event_index"]:
        if c in fwd_returns.columns:
            index_cols.append(c)

    wide = fwd_returns.pivot_table(
        index=index_cols,
        columns="horizon",
        values=value_col,
        aggfunc="first",
    )

    wide = wide.rename(columns=lambda h: f"ret_{int(h)}d")
    wide = wide.reset_index()

    return wide


def build_event_vs_baseline_summary(
    df: pd.DataFrame,
    fwd_returns: pd.DataFrame,
    horizons: Iterable[int],
    price_col: str = "close",
) -> pd.DataFrame:
    """
    跟 baseline 比較，大跌後進場，有沒有比一般隨便一天進場更好？
    Compare event-conditioned forward returns vs unconditional baseline.

    Returns
    -------
    pd.DataFrame
        Columns include:
        horizon, event_mean_return, baseline_mean_return,
        event_win_rate, baseline_win_rate, event_n, baseline_n, alpha_mean
    """
    horizons = list(horizons)
    if len(horizons) == 0:
        raise ValueError("horizons must not be empty.")

    baseline = compute_baseline_forward_returns(
        df=df,
        horizons=horizons,
        price_col=price_col,
    )

    event_summary = summarize_event_returns(
        fwd_returns[fwd_returns["horizon"].isin(horizons)].copy(),
        group_cols=["horizon"],
    )

    base_summary = summarize_event_returns(
        baseline.rename(columns={"date": "event_date"}).copy(),
        group_cols=["horizon"],
    )

    merged = event_summary.merge(
        base_summary,
        on="horizon",
        suffixes=("_event", "_baseline"),
        how="outer",
    )

    if merged.empty:
        return merged

    merged["alpha_mean"] = (
        merged["mean_return_event"] - merged["mean_return_baseline"]
    )
    merged["alpha_median"] = (
        merged["median_return_event"] - merged["median_return_baseline"]
    )
    merged["alpha_win_rate"] = (
        merged["win_rate_event"] - merged["win_rate_baseline"]
    )

    # rename counts for clarity
    merged = merged.rename(
        columns={
            "n_events_event": "event_n",
            "n_events_baseline": "baseline_n",
        }
    )

    ordered_cols = [
        "horizon",
        "event_n",
        "baseline_n",
        "mean_return_event",
        "mean_return_baseline",
        "alpha_mean",
        "median_return_event",
        "median_return_baseline",
        "alpha_median",
        "win_rate_event",
        "win_rate_baseline",
        "alpha_win_rate",
        "std_return_event",
        "std_return_baseline",
        "p25_return_event",
        "p25_return_baseline",
        "p75_return_event",
        "p75_return_baseline",
    ]

    other_cols = [c for c in merged.columns if c not in ordered_cols]
    return merged[ordered_cols + other_cols].sort_values("horizon").reset_index(drop=True)


def prepare_heatmap_table(
    event_summary: pd.DataFrame,
    value_col: str = "mean_return",
    index_col: str = "threshold",
    column_col: str = "horizon",
) -> pd.DataFrame:
    """
    Convert summarized event statistics to matrix form for heatmap plotting.
    """
    required = [index_col, column_col, value_col]
    missing = [c for c in required if c not in event_summary.columns]
    if missing:
        raise ValueError(f"Missing required columns for heatmap: {missing}")

    heatmap_df = event_summary.pivot(
        index=index_col,
        columns=column_col,
        values=value_col,
    )

    # sort threshold from shallow to deep drawdown
    try:
        heatmap_df = heatmap_df.sort_index()
    except Exception:
        pass

    try:
        heatmap_df = heatmap_df[sorted(heatmap_df.columns)]
    except Exception:
        pass

    return heatmap_df


def compute_average_event_path(
    paths_df: pd.DataFrame,
    group_col: str | None = "threshold",
) -> pd.DataFrame:
    """
    把事件前後的價格路徑做平均
    Compute average event relative price path around shock date.

    Parameters
    ----------
    paths_df : pd.DataFrame
        Output from extract_event_window_paths()
    group_col : str | None
        Usually 'threshold'. If None, averages all events together.

    Returns
    -------
    pd.DataFrame
        Columns:
        - day_rel
        - mean_event_relative_price
        - median_event_relative_price
        - p25_event_relative_price
        - p75_event_relative_price
        - n_events
        and optionally group_col
    """
    required = ["day_rel", "event_relative_price"]
    missing = [c for c in required if c not in paths_df.columns]
    if missing:
        raise ValueError(f"Missing required columns in paths_df: {missing}")

    work = paths_df.copy()

    if group_col is not None and group_col not in work.columns:
        raise ValueError(f"group_col '{group_col}' not found in paths_df.")

    groupers = ["day_rel"] if group_col is None else [group_col, "day_rel"]

    rows = []
    for keys, grp in work.groupby(groupers, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)

        s = grp["event_relative_price"].dropna()

        row = {
            "mean_event_relative_price": float(s.mean()) if len(s) else np.nan,
            "median_event_relative_price": float(s.median()) if len(s) else np.nan,
            "p25_event_relative_price": float(s.quantile(0.25)) if len(s) else np.nan,
            "p75_event_relative_price": float(s.quantile(0.75)) if len(s) else np.nan,
            "n_obs": int(len(s)),
            "n_events": int(grp["event_date"].nunique()) if "event_date" in grp.columns else np.nan,
        }

        if group_col is None:
            row["day_rel"] = keys[0]
        else:
            row[group_col] = keys[0]
            row["day_rel"] = keys[1]

        rows.append(row)

    out = pd.DataFrame(rows)

    sort_cols = [c for c in [group_col, "day_rel"]
                 if c is not None and c in out.columns]
    return out.sort_values(sort_cols).reset_index(drop=True)
