"""
All-in strategy simulation: buy full position at event date or the next day 
and hold for a fixed horizon (e.g. 1 year). 
This is a simple benchmark strategy to compare against more complex strategies.


                             
"""


from __future__ import annotations
from importlib.resources import path

import numpy as np
import pandas as pd


# def _compute_path_drawdown(price_series: pd.Series) -> float:
#     """
#     Compute max drawdown along a price path.
#     Returns a negative number (or 0).
#     """
#     s = pd.to_numeric(price_series, errors="coerce").dropna()
#     if len(s) == 0:
#         return np.nan

#     running_peak = s.cummax()
#     drawdown = s / running_peak - 1.0
#     return float(drawdown.min())

def _simulate_all_in_nav_path(
    price_path: pd.Series,
    initial_cash: float = 1.0,
) -> pd.Series:
    price_path = pd.to_numeric(price_path, errors="coerce").dropna()
    if len(price_path) == 0:
        return pd.Series(dtype=float)

    shares = initial_cash / price_path.iloc[0]
    nav = shares * price_path
    return pd.Series(nav, index=price_path.index)


def _compute_all_in_nav_drawdown(nav: pd.Series) -> float:
    """
    Compute max drawdown along a NAV path.
    Returns a negative number (or 0).
    """
    nav = pd.to_numeric(nav, errors="coerce").dropna()
    if len(nav) == 0:
        return np.nan

    running_peak = nav.cummax()
    drawdown = nav / running_peak - 1.0
    return float(drawdown.min())


def simulate_all_in(
    df: pd.DataFrame,
    events: pd.DataFrame,
    holding_days: int = 252,
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Buy full position on the event day and hold for fixed horizon.
    """
    required_df = ["date", price_col]
    missing_df = [c for c in required_df if c not in df.columns]
    if missing_df:
        raise ValueError(f"Missing required columns in df: {missing_df}")

    required_ev = ["event_date", "event_index"]
    missing_ev = [c for c in required_ev if c not in events.columns]
    if missing_ev:
        raise ValueError(f"Missing required columns in events: {missing_ev}")

    work = df.copy().reset_index(drop=True)
    work = work.sort_values("date").reset_index(drop=True)

    rows = []

    for _, ev in events.iterrows():
        event_idx = int(ev["event_index"])
        if event_idx < 0 or event_idx >= len(work):
            continue

        exit_idx = event_idx + holding_days
        if exit_idx >= len(work):
            continue

        entry_price = float(work.loc[event_idx, price_col])
        exit_price = float(work.loc[exit_idx, price_col])

        price_path = work.loc[event_idx:exit_idx, price_col]
        nav_path = _simulate_all_in_nav_path(price_path=price_path)

        strategy_max_drawdown = _compute_all_in_nav_drawdown(nav_path)
        post_entry_max_drawdown = strategy_max_drawdown

        total_return = nav_path.iloc[-1] / nav_path.iloc[0] - 1.0
        annualized_return = (1.0 + total_return) ** (252 / holding_days) - 1.0

        row = {
            "event_date": pd.to_datetime(ev["event_date"]),
            "event_index": event_idx,
            "strategy": "all_in",
            "entry_date": pd.to_datetime(work.loc[event_idx, "date"]),
            "exit_date": pd.to_datetime(work.loc[exit_idx, "date"]),
            "entry_index": event_idx,
            "exit_index": exit_idx,
            "holding_days": int(holding_days),
            "entry_price": entry_price,
            "avg_entry_price": entry_price,
            "exit_price": exit_price,
            "total_return": float(total_return),
            "annualized_return": float(annualized_return),
            "post_entry_max_drawdown": float(post_entry_max_drawdown),
            "strategy_max_drawdown": float(strategy_max_drawdown),
            "post_entry_market_drawdown": float(post_entry_max_drawdown),
            "n_buys": 1,
        }

        for col in ["threshold", "drawdown", "rolling_peak", "close"]:
            if col in ev.index:
                row[col] = ev[col]

        rows.append(row)

    return pd.DataFrame(rows)


def plot_forward_return_distribution(
    df,
    x="horizon",
    y="forward_return",
    hue="threshold",
    figsize=(9, 5),
    title="Forward Return Distribution by Horizon and Rolling Drawdown Threshold",
    show_zero_line=True,
    save_path=None,
):
    import matplotlib.pyplot as plt
    import seaborn as sns

    fig, ax = plt.subplots(figsize=figsize)

    sns.boxplot(data=df, x=x, y=y, hue=hue, ax=ax)

    if show_zero_line:
        ax.axhline(0, linestyle="--", linewidth=1)

    ax.set_title(title)
    ax.set_xlabel("Horizon (trading days)")
    ax.set_ylabel("Forward Return")

    plt.tight_layout()

    if save_path is not None:
        fig.savefig(save_path, dpi=120)

    return fig, ax
