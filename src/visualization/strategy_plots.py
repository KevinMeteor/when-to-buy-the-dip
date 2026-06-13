"""
Plot functions for visualizing the performance and characteristics of trading strategies. This includes:
- Plotting cumulative returns and drawdowns over time
- Plotting return distributions and boxplots for different strategies
- Plotting post-entry drawdown distributions

"""


from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from src.visualization.style import (
    FIGSIZE_STANDARD,
    FIGSIZE_WIDE,
    FIGSIZE_COMPACT,
    apply_plot_style,
    finalize_figure,
)


def plot_strategy_performance(
    strategy_summary: pd.DataFrame,
    metric_col: str = "mean_total_return",
    figsize: tuple[int, int] = FIGSIZE_COMPACT,
    save_path: Optional[str | Path] = None,
):
    """
    Bar chart of strategy-level summary metric.
    """
    apply_plot_style()

    required = ["strategy", metric_col]
    missing = [c for c in required if c not in strategy_summary.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(strategy_summary["strategy"].astype(
        str), strategy_summary[metric_col])
    ax.set_title(f"{metric_col} by Strategy")
    ax.set_xlabel("Strategy")
    ax.set_ylabel(metric_col)
    ax.grid(True, axis="y", alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_strategy_distribution(
    results: pd.DataFrame,
    metric_col: str = "total_return",
    figsize: tuple[int, int] = FIGSIZE_STANDARD,
    save_path: Optional[str | Path] = None,
):
    """
    Boxplot-like comparison using matplotlib's boxplot.
    """
    apply_plot_style()

    required = ["strategy", metric_col]
    missing = [c for c in required if c not in results.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    grouped = []
    labels = []

    for strategy, grp in results.groupby("strategy", dropna=False):
        s = grp[metric_col].dropna()
        if len(s) == 0:
            continue
        grouped.append(s.values)
        labels.append(str(strategy))

    if len(grouped) == 0:
        raise ValueError(
            "No non-empty groups available for distribution plot.")

    fig, ax = plt.subplots(figsize=figsize)
    ax.boxplot(grouped, tick_labels=labels)
    ax.axhline(0.0, linestyle="--")
    ax.set_title(f"{metric_col} Distribution by Strategy")
    ax.set_xlabel("Strategy")
    ax.set_ylabel(metric_col)
    ax.grid(True, axis="y", alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_drawdown_after_entry(
    strategy_summary: pd.DataFrame,
    metric_col: str = "mean_post_entry_max_drawdown",
    y_log_scale: bool = False,
    figsize: tuple[int, int] = FIGSIZE_COMPACT,
    save_path: Optional[str | Path] = None,
):
    """
    Bar chart of average post-entry max drawdown by strategy.
    """
    apply_plot_style()

    required = ["strategy", metric_col]
    missing = [c for c in required if c not in strategy_summary.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(strategy_summary["strategy"].astype(
        str), strategy_summary[metric_col], log=y_log_scale)
    ax.set_title(f"{metric_col} by Strategy")
    ax.set_xlabel("Strategy")
    ax.set_ylabel(metric_col)
    ax.grid(True, axis="y", alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_strategy_by_threshold(
    summary_by_threshold: pd.DataFrame,
    metric_col: str = "mean_total_return",
    figsize: tuple[int, int] = FIGSIZE_WIDE,
    save_path: Optional[str | Path] = None,
):
    """
    Multi-line chart: one line per strategy, x-axis = threshold.
    """
    apply_plot_style()

    required = ["threshold", "strategy", metric_col]
    missing = [c for c in required if c not in summary_by_threshold.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)

    for strategy, grp in summary_by_threshold.groupby("strategy", dropna=False):
        grp = grp.sort_values("threshold")
        ax.plot(grp["threshold"], grp[metric_col],
                marker="o", label=str(strategy))

    threhold = np.unique(summary_by_threshold["threshold"], sorted=True)
    ax.set_xticks(threhold)

    ax.set_title(f"{metric_col} by Threshold and Strategy")
    ax.set_xlabel("Threshold")
    ax.set_ylabel(metric_col)
    ax.grid(True, alpha=0.3)
    ax.legend()

    finalize_figure(fig, save_path=save_path)
    return fig, ax
