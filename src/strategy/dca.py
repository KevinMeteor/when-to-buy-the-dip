"""
DCA (Dollar-Cost Averaging) strategy simulation functions.
This strategy splits the capital into equal slices across a fixed DCA window (e.g. 3 months) 
and buys at regular intervals (e.g. every month) after the event date.

This is a more gradual approach compared to the all-in strategy and can help mitigate timing risk.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


# def _compute_path_drawdown(price_series: pd.Series) -> float:
#     """
#     Compute max drawdown along a price path (not NAV).
#     Returns a negative number (or 0).
#     """
#     s = pd.to_numeric(price_series, errors="coerce").dropna()
#     if len(s) == 0:
#         return np.nan

#     running_peak = s.cummax()
#     drawdown = s / running_peak - 1.0
#     return float(drawdown.min())


def _compute_nav_drawdown(nav: pd.Series) -> float:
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


def _simulate_dca_nav_path(
    price_path: pd.Series,
    dca_days: int = 63,
    n_slices: int = 3,
    initial_cash: float = 1.0,
) -> pd.Series:
    price_path = pd.to_numeric(price_path, errors="coerce").dropna()
    if len(price_path) == 0:
        return pd.Series(dtype=float)

    cash = initial_cash
    shares = 0.0
    nav_values = []

    if n_slices <= 1:
        buy_locs = [0]
    else:
        buy_locs = np.linspace(
            0, dca_days, n_slices).round().astype(int).tolist()
        buy_locs = sorted(set(i for i in buy_locs if i < len(price_path)))

    amount_per_slice = initial_cash / n_slices

    for t, price in enumerate(price_path):
        if t in buy_locs and cash > 0:
            buy_amount = min(amount_per_slice, cash)
            shares += buy_amount / price
            cash -= buy_amount

        nav_values.append(cash + shares * price)

    return pd.Series(nav_values, index=price_path.index)


def simulate_dca(
    df: pd.DataFrame,
    events: pd.DataFrame,
    holding_days: int = 252,
    dca_days: int = 63,
    n_slices: int = 3,
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Split capital equally across n_slices during the DCA window.

    Example:
    - dca_days=63, n_slices=3
    - invest at event day, ~day 21, ~day 42
    - evaluate terminal value at event day + holding_days
    """
    required_df = ["date", price_col]
    missing_df = [c for c in required_df if c not in df.columns]
    if missing_df:
        raise ValueError(f"Missing required columns in df: {missing_df}")

    required_ev = ["event_date", "event_index"]
    missing_ev = [c for c in required_ev if c not in events.columns]
    if missing_ev:
        raise ValueError(f"Missing required columns in events: {missing_ev}")

    if n_slices <= 0:
        raise ValueError("n_slices must be positive.")
    if dca_days < 0:
        raise ValueError("dca_days must be >= 0.")
    if holding_days <= 0:
        raise ValueError("holding_days must be positive.")

    work = df.copy().reset_index(drop=True)
    work = work.sort_values("date").reset_index(drop=True)

    rows = []

    for _, ev in events.iterrows():
        event_idx = int(ev["event_index"])
        exit_idx = event_idx + holding_days

        if event_idx < 0 or event_idx >= len(work):
            continue
        if exit_idx >= len(work):
            continue

        if n_slices == 1:
            buy_offsets = [0]
        else:
            buy_offsets = np.linspace(
                0, dca_days, n_slices, dtype=int).tolist()

        buy_indices = [event_idx + int(x) for x in buy_offsets]
        if max(buy_indices) >= len(work):
            continue

        buy_prices = [float(work.loc[idx, price_col]) for idx in buy_indices]
        exit_price = float(work.loc[exit_idx, price_col])

        # equal capital weights
        weights = np.repeat(1.0 / n_slices, n_slices)

        # terminal value = sum(w_i * exit / buy_i)
        terminal_value = float(
            np.sum(weights * (exit_price / np.array(buy_prices))))
        total_return = terminal_value - 1.0
        annualized_return = (1.0 + total_return) ** (252 / holding_days) - 1.0

        avg_entry_price = float(np.sum(weights * np.array(buy_prices)))

        # approximate post-entry drawdown using path from first buy to exit
        path = work.loc[event_idx:exit_idx, price_col]
        # post_entry_max_drawdown = _compute_path_drawdown(path)

        nav_path = _simulate_dca_nav_path(
            price_path=path,
            dca_days=dca_days,
            n_slices=n_slices,
            initial_cash=1.0,
        )

        post_entry_max_drawdown = _compute_nav_drawdown(nav_path)

        row = {
            "event_date": pd.to_datetime(ev["event_date"]),
            "event_index": event_idx,
            "strategy": f"dca_{n_slices}x_{dca_days}d",
            "entry_date": pd.to_datetime(work.loc[event_idx, "date"]),
            "exit_date": pd.to_datetime(work.loc[exit_idx, "date"]),
            "entry_index": event_idx,
            "exit_index": exit_idx,
            "holding_days": int(holding_days),
            "entry_price": buy_prices[0],
            "avg_entry_price": avg_entry_price,
            "exit_price": exit_price,
            "total_return": float(total_return),
            "annualized_return": float(annualized_return),
            "post_entry_max_drawdown": float(post_entry_max_drawdown),
            "n_buys": int(n_slices),
            "dca_days": int(dca_days),
        }

        for col in ["threshold", "drawdown", "rolling_peak", "close"]:
            if col in ev.index:
                row[col] = ev[col]

        rows.append(row)

    return pd.DataFrame(rows)
