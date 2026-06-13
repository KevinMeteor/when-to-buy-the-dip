"""
visualization functions for event study analysis. This includes:
- Plotting price and drawdown over time with event markers
- Plotting return distributions for different event buckets
- Plotting heatmaps of return statistics by threshold and horizon
- Plotting event window paths for individual events


"""


# from __future__ import annotations

# from pathlib import Path
# from typing import Optional

# import matplotlib.pyplot as plt
# import pandas as pd


# def _ensure_parent_dir(save_path: Optional[str | Path]) -> None:
#     if save_path is None:
#         return
#     Path(save_path).parent.mkdir(parents=True, exist_ok=True)


# def plot_return_distribution(
#     fwd_returns: pd.DataFrame,
#     horizon: int,
#     threshold: float | None = None,
#     value_col: str = "forward_return",
#     bins: int = 30,
#     figsize: tuple[int, int] = (8, 5),
#     save_path: Optional[str | Path] = None,
# ):
#     """
#     Histogram of forward returns for a selected horizon.
#     """
#     if value_col not in fwd_returns.columns:
#         raise ValueError(f"'{value_col}' not found in fwd_returns.")
#     if "horizon" not in fwd_returns.columns:
#         raise ValueError("'horizon' not found in fwd_returns.")

#     data = fwd_returns[fwd_returns["horizon"] == horizon].copy()

#     if threshold is not None:
#         if "threshold" not in data.columns:
#             raise ValueError("'threshold' column not found in fwd_returns.")
#         data = data[data["threshold"] == threshold]

#     s = data[value_col].dropna()

#     if len(s) == 0:
#         raise ValueError("No data available for selected horizon/threshold.")

#     fig, ax = plt.subplots(figsize=figsize)
#     ax.hist(s, bins=bins)
#     ax.axvline(0.0, linestyle="--")
#     ax.set_title(
#         f"Forward Return Distribution ({horizon}d)"
#         + (f" | threshold={threshold:.0%}" if threshold is not None else "")
#     )
#     ax.set_xlabel("Forward Return")
#     ax.set_ylabel("Frequency")
#     ax.grid(True, alpha=0.3)

#     plt.tight_layout()

#     if save_path is not None:
#         _ensure_parent_dir(save_path)
#         plt.savefig(save_path, dpi=150, bbox_inches="tight")

#     return fig, ax


# def plot_return_heatmap(
#     heatmap_df: pd.DataFrame,
#     title: str = "Event Study Heatmap",
#     figsize: tuple[int, int] = (8, 5),
#     fmt: str = ".2%",
#     save_path: Optional[str | Path] = None,
# ):
#     """
#     Heatmap from a pivoted DataFrame (threshold x horizon).
#     Uses pure matplotlib.
#     """
#     if heatmap_df.empty:
#         raise ValueError("heatmap_df is empty.")

#     fig, ax = plt.subplots(figsize=figsize)

#     im = ax.imshow(heatmap_df.values, aspect="auto")

#     ax.set_xticks(range(len(heatmap_df.columns)))
#     ax.set_xticklabels([str(c) for c in heatmap_df.columns])

#     ax.set_yticks(range(len(heatmap_df.index)))
#     y_labels = []
#     for idx in heatmap_df.index:
#         if isinstance(idx, (int, float)):
#             y_labels.append(f"{idx:.0%}")
#         else:
#             y_labels.append(str(idx))
#     ax.set_yticklabels(y_labels)

#     ax.set_xlabel("Horizon (days)")
#     ax.set_ylabel("Drawdown Threshold")
#     ax.set_title(title)

#     # annotate cells
#     for i in range(heatmap_df.shape[0]):
#         for j in range(heatmap_df.shape[1]):
#             val = heatmap_df.iloc[i, j]
#             text = "" if pd.isna(val) else format(val, fmt)
#             ax.text(j, i, text, ha="center", va="center")

#     fig.colorbar(im, ax=ax)
#     plt.tight_layout()

#     if save_path is not None:
#         _ensure_parent_dir(save_path)
#         plt.savefig(save_path, dpi=150, bbox_inches="tight")

#     return fig, ax


# def plot_event_window_average_paths(
#     avg_paths_df: pd.DataFrame,
#     group_col: str | None = "threshold",
#     value_col: str = "mean_normalized_price",
#     figsize: tuple[int, int] = (9, 5),
#     save_path: Optional[str | Path] = None,
# ):
#     """
#     Plot average normalized paths around event day.
#     """
#     if "day_rel" not in avg_paths_df.columns:
#         raise ValueError("'day_rel' not found in avg_paths_df.")
#     if value_col not in avg_paths_df.columns:
#         raise ValueError(f"'{value_col}' not found in avg_paths_df.")

#     fig, ax = plt.subplots(figsize=figsize)

#     if group_col is None:
#         ax.plot(avg_paths_df["day_rel"],
#                 avg_paths_df[value_col], label="Average path")
#     else:
#         if group_col not in avg_paths_df.columns:
#             raise ValueError(
#                 f"group_col '{group_col}' not found in avg_paths_df.")

#         for key, grp in avg_paths_df.groupby(group_col, dropna=False):
#             label = f"{group_col}={key:.0%}" if isinstance(
#                 key, (int, float)) else f"{group_col}={key}"
#             ax.plot(grp["day_rel"], grp[value_col], label=label)

#     ax.axvline(0, linestyle="--")
#     ax.axhline(1.0, linestyle="--")
#     ax.set_title("Average Event Window Path")
#     ax.set_xlabel("Trading Days Relative to Event")
#     ax.set_ylabel("Normalized Price")
#     ax.grid(True, alpha=0.3)
#     ax.legend()

#     plt.tight_layout()

#     if save_path is not None:
#         _ensure_parent_dir(save_path)
#         plt.savefig(save_path, dpi=150, bbox_inches="tight")

#     return fig, ax


# def plot_event_vs_baseline(
#     compare_df: pd.DataFrame,
#     metric_event: str = "mean_return_event",
#     metric_baseline: str = "mean_return_baseline",
#     figsize: tuple[int, int] = (8, 5),
#     save_path: Optional[str | Path] = None,
# ):
#     """
#     Compare event-conditioned vs baseline metric across horizons.
#     """
#     required = ["horizon", metric_event, metric_baseline]
#     missing = [c for c in required if c not in compare_df.columns]
#     if missing:
#         raise ValueError(f"Missing required columns: {missing}")

#     fig, ax = plt.subplots(figsize=figsize)

#     ax.plot(compare_df["horizon"], compare_df[metric_event],
#             marker="o", label="Event")
#     ax.plot(compare_df["horizon"], compare_df[metric_baseline],
#             marker="o", label="Baseline")

#     ax.axhline(0.0, linestyle="--")
#     ax.set_title("Event vs Baseline Forward Return")
#     ax.set_xlabel("Horizon (days)")
#     ax.set_ylabel("Return")
#     ax.grid(True, alpha=0.3)
#     ax.legend()

#     plt.tight_layout()

#     if save_path is not None:
#         _ensure_parent_dir(save_path)
#         plt.savefig(save_path, dpi=150, bbox_inches="tight")

#     return fig, ax


# def plot_win_rate_vs_baseline(
#     compare_df: pd.DataFrame,
#     figsize: tuple[int, int] = (8, 5),
#     save_path: Optional[str | Path] = None,
# ):
#     """
#     Compare event-conditioned win rate vs baseline win rate.
#     """
#     required = ["horizon", "win_rate_event", "win_rate_baseline"]
#     missing = [c for c in required if c not in compare_df.columns]
#     if missing:
#         raise ValueError(f"Missing required columns: {missing}")

#     fig, ax = plt.subplots(figsize=figsize)

#     ax.plot(compare_df["horizon"],
#             compare_df["win_rate_event"], marker="o", label="Event")
#     ax.plot(compare_df["horizon"], compare_df["win_rate_baseline"],
#             marker="o", label="Baseline")

#     ax.axhline(0.5, linestyle="--")
#     ax.set_title("Win Rate: Event vs Baseline")
#     ax.set_xlabel("Horizon (days)")
#     ax.set_ylabel("Win Rate")
#     ax.grid(True, alpha=0.3)
#     ax.legend()

#     plt.tight_layout()

#     if save_path is not None:
#         _ensure_parent_dir(save_path)
#         plt.savefig(save_path, dpi=150, bbox_inches="tight")

#     return fig, ax


from __future__ import annotations

from typing import Optional
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

from src.visualization.style import (
    FIGSIZE_STANDARD,
    FIGSIZE_WIDE,
    FIGSIZE_COMPACT,
    apply_plot_style,
    finalize_figure,
)


def plot_return_distribution(
    fwd_returns: pd.DataFrame,
    horizon: int,
    threshold: float | None = None,
    value_col: str = "forward_return",
    bins: int = 30,
    figsize: tuple[int, int] = FIGSIZE_STANDARD,
    save_path: Optional[str | Path] = None,
):
    """
    Histogram of forward returns for a selected horizon.
    """
    apply_plot_style()

    if value_col not in fwd_returns.columns:
        raise ValueError(f"'{value_col}' not found in fwd_returns.")
    if "horizon" not in fwd_returns.columns:
        raise ValueError("'horizon' not found in fwd_returns.")

    data = fwd_returns[fwd_returns["horizon"] == horizon].copy()

    if threshold is not None:
        if "threshold" not in data.columns:
            raise ValueError("'threshold' column not found in fwd_returns.")
        data = data[data["threshold"] == threshold]

    s = data[value_col].dropna()

    if len(s) == 0:
        raise ValueError("No data available for selected horizon/threshold.")

    fig, ax = plt.subplots(figsize=figsize)
    ax.hist(s, bins=bins)
    ax.axvline(0.0, linestyle="--")
    ax.set_title(
        f"Forward Return Distribution ({horizon}d)"
        + (f" | threshold={threshold:.0%}" if threshold is not None else "")
    )
    ax.set_xlabel("Forward Return")
    ax.set_ylabel("Frequency")
    ax.grid(True, alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_return_heatmap(
    heatmap_df: pd.DataFrame,
    title: str = "Event Study Heatmap",
    figsize: tuple[int, int] = FIGSIZE_WIDE,
    fmt: str = ".2%",
    save_path: Optional[str | Path] = None,
):
    """
    Heatmap from a pivoted DataFrame (threshold x horizon).
    Uses pure matplotlib.
    """
    apply_plot_style()

    if heatmap_df.empty:
        raise ValueError("heatmap_df is empty.")

    fig, ax = plt.subplots(figsize=figsize)

    im = ax.imshow(heatmap_df.values, aspect="auto")

    ax.set_xticks(range(len(heatmap_df.columns)))
    ax.set_xticklabels([str(c) for c in heatmap_df.columns])

    ax.set_yticks(range(len(heatmap_df.index)))
    y_labels = []
    for idx in heatmap_df.index:
        if isinstance(idx, (int, float)):
            y_labels.append(f"{idx:.0%}")
        else:
            y_labels.append(str(idx))
    ax.set_yticklabels(y_labels)

    ax.set_xlabel("Horizon (days)")
    ax.set_ylabel("Drawdown Threshold")
    ax.set_title(title)

    for i in range(heatmap_df.shape[0]):
        for j in range(heatmap_df.shape[1]):
            val = heatmap_df.iloc[i, j]
            text = "" if pd.isna(val) else format(val, fmt)
            ax.text(j, i, text, ha="center", va="center")

    fig.colorbar(im, ax=ax)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_event_window_average_paths(
    avg_paths_df: pd.DataFrame,
    group_col: str | None = "threshold",
    value_col: str = "mean_event_relative_price",
    figsize: tuple[int, int] = FIGSIZE_WIDE,
    save_path: Optional[str | Path] = None,
):
    """
    Plot average event relative price paths around event day.
    """
    apply_plot_style()

    if "day_rel" not in avg_paths_df.columns:
        raise ValueError("'day_rel' not found in avg_paths_df.")
    if value_col not in avg_paths_df.columns:
        raise ValueError(f"'{value_col}' not found in avg_paths_df.")

    fig, ax = plt.subplots(figsize=figsize)

    if group_col is None:
        ax.plot(avg_paths_df["day_rel"],
                avg_paths_df[value_col], label="Average path")
    else:
        if group_col not in avg_paths_df.columns:
            raise ValueError(
                f"group_col '{group_col}' not found in avg_paths_df.")

        for key, grp in avg_paths_df.groupby(group_col, dropna=False):
            label = f"{group_col}={key:.0%}" if isinstance(
                key, (int, float)) else f"{group_col}={key}"
            ax.plot(grp["day_rel"], grp[value_col], label=label)

    ax.axvline(0, linestyle="--")
    ax.axhline(1.0, linestyle="--")
    ax.set_title("Average Event Window Path")
    ax.set_xlabel("Trading Days Relative to Event")
    ax.set_ylabel("Event Relative Price")
    ax.grid(True, alpha=0.3)
    ax.legend()

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_event_vs_baseline(
    compare_df: pd.DataFrame,
    metric_event: str = "mean_return_event",
    metric_baseline: str = "mean_return_baseline",
    figsize: tuple[int, int] = FIGSIZE_STANDARD,
    save_path: Optional[str | Path] = None,
):
    """
    Compare event-conditioned vs baseline metric across horizons.
    """
    apply_plot_style()

    required = ["horizon", metric_event, metric_baseline]
    missing = [c for c in required if c not in compare_df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)

    ax.plot(compare_df["horizon"], compare_df[metric_event],
            marker="o", label="Event")
    ax.plot(compare_df["horizon"], compare_df[metric_baseline],
            marker="o", label="Baseline")

    ax.axhline(0.0, linestyle="--")
    ax.set_title("Event vs Baseline Forward Return")
    ax.set_xlabel("Horizon (days)")
    ax.set_ylabel("Return")
    ax.grid(True, alpha=0.3)
    ax.legend()

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_win_rate_vs_baseline(
    compare_df: pd.DataFrame,
    figsize: tuple[int, int] = FIGSIZE_STANDARD,
    save_path: Optional[str | Path] = None,
):
    """
    Compare event-conditioned win rate vs baseline win rate.
    """
    apply_plot_style()

    required = ["horizon", "win_rate_event", "win_rate_baseline"]
    missing = [c for c in required if c not in compare_df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    fig, ax = plt.subplots(figsize=figsize)

    ax.plot(compare_df["horizon"],
            compare_df["win_rate_event"], marker="o", label="Event")
    ax.plot(compare_df["horizon"], compare_df["win_rate_baseline"],
            marker="o", label="Baseline")

    ax.axhline(0.5, linestyle="--")
    ax.set_title("Win Rate: Event vs Baseline")
    ax.set_xlabel("Horizon (days)")
    ax.set_ylabel("Win Rate")
    ax.grid(True, alpha=0.3)
    ax.legend()

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_strategy_bar_placeholder(
    summary_df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    figsize: tuple[int, int] = FIGSIZE_COMPACT,
    save_path: Optional[str | Path] = None,
):
    """
    Optional helper for compact bar-style comparisons.
    Can be reused later for strategy / recovery summary charts.
    """
    apply_plot_style()

    if x_col not in summary_df.columns or y_col not in summary_df.columns:
        raise ValueError(f"Missing required columns: {x_col}, {y_col}")

    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(summary_df[x_col].astype(str), summary_df[y_col])
    ax.set_title(title)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    ax.grid(True, axis="y", alpha=0.3)

    finalize_figure(fig, save_path=save_path)
    return fig, ax


def plot_forward_return_distribution(
    df: pd.DataFrame,
    x="horizon",
    y="forward_return",
    hue="threshold",
    figsize: tuple[int, int] = FIGSIZE_COMPACT,
    title: str = "Forward Return Distribution by Horizon and Rolling Drawdown Threshold",
    show_zero_line=True,
    save_path: Optional[str | Path] = None,
):
    # import matplotlib.pyplot as plt
    # import seaborn as sns
    apply_plot_style()

    fig, ax = plt.subplots(figsize=figsize)

    sns.boxplot(data=df, x=x, y=y, hue=hue, ax=ax)

    if show_zero_line:
        ax.axhline(0, linestyle="--", linewidth=1)

    ax.set_title(title)
    ax.set_xlabel("Horizon (trading days)")
    ax.set_ylabel("Forward Return")

    plt.tight_layout()

    # if save_path is not None:
    #     fig.savefig(save_path, dpi=120)

    finalize_figure(fig, save_path=save_path)

    return fig, ax
