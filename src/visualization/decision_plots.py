"""
Plotting functions for decision dashboards. This includes:
- Plotting decision scores over time with event markers

"""


# def plot_decision_dashboard(decision_df, save_path=None):
#     pass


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


def plot_shock_score_distribution(
    score_df: pd.DataFrame,
    bins: int = 20,
    figsize: tuple[int, int] = FIGSIZE_STANDARD,
    save_path: Optional[str | Path] = None,
):
    """
    Histogram of shock scores.
    """
    apply_plot_style()

    if "shock_score" not in score_df.columns:
        raise ValueError("score_df must contain 'shock_score'.")

    s = score_df["shock_score"].dropna()
    if len(s) == 0:
        raise ValueError("No shock_score values available.")

    fig, ax = plt.subplots(figsize=figsize)
    ax.hist(s, bins=bins)
    ax.set_title("Shock Score Distribution")
    ax.set_xlabel("Shock Score")
    ax.set_ylabel("Frequency")
    ax.grid(True, alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_score_by_threshold(
    score_summary: pd.DataFrame,
    metric_col: str = "mean_shock_score",
    figsize: tuple[int, int] = FIGSIZE_COMPACT,
    save_path: Optional[str | Path] = None,
):
    """
    Bar chart of average score by threshold.
    """
    apply_plot_style()

    required = ["threshold", metric_col]
    missing = [c for c in required if c not in score_summary.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)
    x = score_summary["threshold"].apply(lambda x: f"{x:.0%}")
    y = score_summary[metric_col]

    ax.bar(x, y)
    ax.set_title(f"{metric_col} by Threshold")
    ax.set_xlabel("Threshold")
    ax.set_ylabel(metric_col)
    ax.grid(True, axis="y", alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_recommendation_counts(
    recommendation_summary: pd.DataFrame,
    figsize: tuple[int, int] = FIGSIZE_COMPACT,
    save_path: Optional[str | Path] = None,
):
    """
    Bar chart of recommendation counts.
    """
    apply_plot_style()

    required = ["recommendation", "count"]
    missing = [c for c in required if c not in recommendation_summary.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(recommendation_summary["recommendation"].astype(
        str), recommendation_summary["count"])
    ax.set_title("Recommendation Counts")
    ax.set_xlabel("Recommendation")
    ax.set_ylabel("Count")
    ax.grid(True, axis="y", alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_score_vs_recommendation(
    recommendation_df: pd.DataFrame,
    BUY_THRESHOLD: float,
    SCALE_IN_THRESHOLD: float,
    figsize: tuple[int, int] = FIGSIZE_WIDE,
    save_path: Optional[str | Path] = None,
):
    """
    Scatter of event-level shock score over time, colored by recommendation label via separate groups.
    """
    
    apply_plot_style()

    required = ["event_date", "shock_score", "recommendation"]
    missing = [c for c in required if c not in recommendation_df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)

    for rec, grp in recommendation_df.groupby("recommendation", dropna=False):
        ax.scatter(grp["event_date"], grp["shock_score"], label=str(rec))

    ax.axhline(BUY_THRESHOLD, color="green", linestyle="--", label="Buy Threshold")
    ax.axhline(SCALE_IN_THRESHOLD, color="orange", linestyle="--", label="Scale-In Threshold")
    
    ax.set_title("Shock Score and Recommendation by Event")
    ax.set_xlabel("Event Date")
    ax.set_ylabel("Shock Score")
    ax.grid(True, alpha=0.3)
    ax.legend()

    finalize_figure(fig, save_path=save_path)
    return fig, ax
