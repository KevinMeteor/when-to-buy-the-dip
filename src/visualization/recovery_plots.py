"""
Plots for visualizing recovery probabilities and times after a market dip. This includes:
- Recovery probability curves over time
- Distribution of recovery times
- Recovery performance by drawdown threshold

"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd

from src.visualization.style import (
    FIGSIZE_STANDARD,
    FIGSIZE_WIDE,
    FIGSIZE_COMPACT,
    apply_plot_style,
    finalize_figure,
)


def plot_recovery_probability_curve(
    recovery_curve_df: pd.DataFrame,
    group_col: str | None = "threshold",
    figsize: tuple[int, int] = FIGSIZE_WIDE,
    save_path: Optional[str | Path] = None,
):
    """
    Plot recovery probability within horizon.

    Input should be output of recovery_rate_within_horizon().
    """
    apply_plot_style()

    required = ["horizon", "recovery_rate_within"]
    missing = [c for c in required if c not in recovery_curve_df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)

    if group_col is None:
        ax.plot(
            recovery_curve_df["horizon"],
            recovery_curve_df["recovery_rate_within"],
            marker="o",
            label="Recovery probability",
        )
    else:
        if group_col not in recovery_curve_df.columns:
            raise ValueError(f"group_col '{group_col}' not found.")

        for key, grp in recovery_curve_df.groupby(group_col, dropna=False):
            label = f"{group_col}={key:.0%}" if isinstance(key, (int, float)) else f"{group_col}={key}"
            ax.plot(
                grp["horizon"],
                grp["recovery_rate_within"],
                marker="o",
                label=label,
            )

    ax.set_title("Recovery Probability Within Horizon")
    ax.set_xlabel("Horizon (trading days)")
    ax.set_ylabel("Recovery Probability")
    ax.grid(True, alpha=0.3)
    ax.legend()

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_recovery_time_distribution(
    recovery_df: pd.DataFrame,
    threshold: float | None = None,
    bins: int = 25,
    figsize: tuple[int, int] = FIGSIZE_STANDARD,
    save_path: Optional[str | Path] = None,
):
    """
    Histogram of recovery days among recovered events only.
    """
    apply_plot_style()

    required = ["recovered", "recovery_days"]
    missing = [c for c in required if c not in recovery_df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    data = recovery_df[recovery_df["recovered"] == True].copy()

    if threshold is not None:
        if "threshold" not in data.columns:
            raise ValueError("'threshold' column not found in recovery_df.")
        data = data[data["threshold"] == threshold]

    s = data["recovery_days"].dropna()

    if len(s) == 0:
        raise ValueError("No recovered events available for selected filter.")

    fig, ax = plt.subplots(figsize=figsize)
    ax.hist(s, bins=bins)
    ax.set_title(
        "Recovery Time Distribution"
        + (f" | threshold={threshold:.0%}" if threshold is not None else "")
    )
    ax.set_xlabel("Recovery Days")
    ax.set_ylabel("Frequency")
    ax.grid(True, alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_recovery_by_threshold(
    recovery_stats: pd.DataFrame,
    metric_col: str = "recovery_rate",
    figsize: tuple[int, int] = FIGSIZE_COMPACT,
    save_path: Optional[str | Path] = None,
):
    """
    Bar chart by threshold for a chosen recovery metric.
    """
    apply_plot_style()

    required = ["threshold", metric_col]
    missing = [c for c in required if c not in recovery_stats.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)

    x = recovery_stats["threshold"].apply(lambda x: f"{x:.0%}")
    y = recovery_stats[metric_col]

    ax.bar(x, y)
    ax.set_title(f"{metric_col} by Threshold")
    ax.set_xlabel("Threshold")
    ax.set_ylabel(metric_col)
    ax.grid(True, axis="y", alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_median_recovery_days_by_threshold(
    recovery_stats: pd.DataFrame,
    figsize: tuple[int, int] = FIGSIZE_COMPACT,
    save_path: Optional[str | Path] = None,
):
    """
    Bar chart of median recovery days by threshold.
    """
    apply_plot_style()

    required = ["threshold", "median_recovery_days"]
    missing = [c for c in required if c not in recovery_stats.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)

    x = recovery_stats["threshold"].apply(lambda x: f"{x:.0%}")
    y = recovery_stats["median_recovery_days"]

    ax.bar(x, y)
    ax.set_title("Median Recovery Days by Threshold")
    ax.set_xlabel("Threshold")
    ax.set_ylabel("Median Recovery Days")
    ax.grid(True, axis="y", alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax