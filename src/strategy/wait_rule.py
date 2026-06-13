# """
# Wait rule strategy implementation.
# This module defines a function to simulate a wait rule strategy,
# where the entry signal is delayed until a stabilization condition is met.
# The function takes in price data, event data, and various parameters to
# control the strategy behavior.

# """

# from __future__ import annotations

# import numpy as np
# import pandas as pd


# def _compute_path_drawdown(price_series: pd.Series) -> float:
#     s = pd.to_numeric(price_series, errors="coerce").dropna()
#     if len(s) == 0:
#         return np.nan

#     running_peak = s.cummax()
#     drawdown = s / running_peak - 1.0
#     return float(drawdown.min())

# def _compute_nav_drawdown(nav_series: pd.Series) -> float:
#     """Compute maximum drawdown of a strategy NAV path."""
#     nav = pd.to_numeric(nav_series, errors="coerce").dropna()
#     if len(nav) == 0:
#         return np.nan

#     running_peak = nav.cummax()
#     drawdown = nav / running_peak - 1.0
#     return float(drawdown.min())


# def _simulate_wait_nav_path(
#     price_path: pd.Series,
#     entry_offset: int | None,
#     initial_cash: float = 1.0,

# ) -> pd.Series:
#     """
#     Simulate NAV for a wait-then-buy strategy.

#     price_path should start at the event date, not the eventual entry date.
#     Before entry, NAV stays as cash.  On entry_offset, all cash is invested.
#     """
#     price_path = pd.to_numeric(price_path, errors="coerce").dropna()
#     if len(price_path) == 0:
#         return pd.Series(dtype=float)

#     cash = initial_cash
#     shares = 0.0
#     nav_values = []

#     for t, price in enumerate(price_path):
#         if entry_offset is not None and t == entry_offset and cash > 0:
#             shares = cash / price
#             cash = 0.0

#         nav_values.append(cash + shares * price)

#     return pd.Series(nav_values, index=price_path.index)


# def simulate_wait_rule(
#     df: pd.DataFrame,
#     events: pd.DataFrame,
#     holding_days: int = 252,
#     rule: str = "price_above_ma20",
#     max_wait_days: int = 60,
#     force_entry_at_deadline: bool = True,
#     price_col: str = "close",
#     ma_col: str = "ma20",
# ) -> pd.DataFrame:
#     """
#     等價格站回 MA20 再進場
#     Wait for a stabilization signal before entry.

#     Supported rules
#     ---------------
#     - price_above_ma20:
#         first day after event where close >= ma20

#     If no signal is found within max_wait_days:
#     - if force_entry_at_deadline=True, enter at deadline day
#     - else skip the event
#     """
#     required_df = ["date", price_col]
#     missing_df = [c for c in required_df if c not in df.columns]
#     if missing_df:
#         raise ValueError(f"Missing required columns in df: {missing_df}")

#     if rule == "price_above_ma20" and ma_col not in df.columns:
#         raise ValueError(f"Rule '{rule}' requires column '{ma_col}' in df.")

#     required_ev = ["event_date", "event_index"]
#     missing_ev = [c for c in required_ev if c not in events.columns]
#     if missing_ev:
#         raise ValueError(f"Missing required columns in events: {missing_ev}")

#     work = df.copy().reset_index(drop=True)
#     work = work.sort_values("date").reset_index(drop=True)

#     rows = []

#     for _, ev in events.iterrows():
#         event_idx = int(ev["event_index"])
#         if event_idx < 0 or event_idx >= len(work):
#             continue

#         entry_idx = None
#         search_start = event_idx + 1
#         search_end = min(len(work) - 1, event_idx + max_wait_days)

#         if search_start <= search_end:
#             window = work.loc[search_start:search_end].copy()

#             if rule == "price_above_ma20":
#                 cond = window[price_col] >= window[ma_col]
#             else:
#                 raise ValueError(f"Unsupported rule: {rule}")

#             hit = window[cond]

#             if not hit.empty:
#                 entry_idx = int(hit.index[0])

#         if entry_idx is None:
#             if force_entry_at_deadline:
#                 entry_idx = search_end
#             else:
#                 continue

#         exit_idx = entry_idx + holding_days
#         if exit_idx >= len(work):
#             continue

#         entry_price = float(work.loc[entry_idx, price_col])
#         exit_price = float(work.loc[exit_idx, price_col])

#         path = work.loc[entry_idx:exit_idx, price_col]
#         nav_path = _simulate_wait_nav_path(
#             price_path=path,

#         post_entry_max_drawdown = _compute_path_drawdown(path)

#         total_return = exit_price / entry_price - 1.0
#         annualized_return = (1.0 + total_return) ** (252 / holding_days) - 1.0

#         row = {
#             "event_date": pd.to_datetime(ev["event_date"]),
#             "event_index": event_idx,
#             "strategy": f"wait_{rule}",
#             "entry_date": pd.to_datetime(work.loc[entry_idx, "date"]),
#             "exit_date": pd.to_datetime(work.loc[exit_idx, "date"]),
#             "entry_index": entry_idx,
#             "exit_index": exit_idx,
#             "holding_days": int(holding_days),
#             "wait_days": int(entry_idx - event_idx),
#             "entry_price": entry_price,
#             "avg_entry_price": entry_price,
#             "exit_price": exit_price,
#             "total_return": float(total_return),
#             "annualized_return": float(annualized_return),
#             "post_entry_max_drawdown": float(post_entry_max_drawdown),
#             "n_buys": 1,
#             "rule": rule,
#             "max_wait_days": int(max_wait_days),
#             "forced_entry": bool(entry_idx == search_end and work.loc[entry_idx, price_col] < work.loc[entry_idx, ma_col]) if rule == "price_above_ma20" else False,
#         }

#         for col in ["threshold", "drawdown", "rolling_peak", "close"]:
#             if col in ev.index:
#                 row[col] = ev[col]

#         rows.append(row)

#     return pd.DataFrame(rows)


"""
Wait rule strategy implementation.

This module defines a function to simulate a wait rule strategy, where the
entry signal is delayed until a stabilization condition is met.  Performance
and drawdown are computed from the strategy NAV path, not only from the raw
price path.  This matters because the strategy holds cash before entry.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _compute_path_drawdown(price_series: pd.Series) -> float:
    """Compute maximum drawdown of a raw price path."""
    s = pd.to_numeric(price_series, errors="coerce").dropna()
    if len(s) == 0:
        return np.nan

    running_peak = s.cummax()
    drawdown = s / running_peak - 1.0
    return float(drawdown.min())


def _compute_nav_drawdown(nav_series: pd.Series) -> float:
    """Compute maximum drawdown of a strategy NAV path."""
    nav = pd.to_numeric(nav_series, errors="coerce").dropna()
    if len(nav) == 0:
        return np.nan

    running_peak = nav.cummax()
    drawdown = nav / running_peak - 1.0
    return float(drawdown.min())


def _simulate_wait_nav_path(
    price_path: pd.Series,
    entry_offset: int | None,
    initial_cash: float = 1.0,
) -> pd.Series:
    """
    Simulate NAV for a wait-then-buy strategy.

    price_path should start at the event date, not the eventual entry date.
    Before entry, NAV stays as cash.  On entry_offset, all cash is invested.
    """
    price_path = pd.to_numeric(price_path, errors="coerce").dropna()
    if len(price_path) == 0:
        return pd.Series(dtype=float)

    cash = float(initial_cash)
    shares = 0.0
    nav_values: list[float] = []

    for t, price in enumerate(price_path):
        if entry_offset is not None and t == entry_offset and cash > 0:
            shares = cash / float(price)
            cash = 0.0

        nav_values.append(cash + shares * float(price))

    return pd.Series(nav_values, index=price_path.index, name="nav")


def simulate_wait_rule(
    df: pd.DataFrame,
    events: pd.DataFrame,
    holding_days: int = 252,
    rule: str = "price_above_ma20",
    max_wait_days: int = 60,
    force_entry_at_deadline: bool = True,
    price_col: str = "close",
    ma_col: str = "ma20",
) -> pd.DataFrame:
    """
    Wait for a stabilization signal before entry.

    Supported rules
    ---------------
    - price_above_ma20:
        first day after event where price_col >= ma_col.

    If no signal is found within max_wait_days:
    - if force_entry_at_deadline=True, enter at deadline day;
    - else skip the event.

    Important
    ---------
    Strategy return and drawdown are computed from the NAV path starting on
    the event date.  Therefore, cash held before entry is correctly reflected
    in the drawdown and return calculations.
    """
    if holding_days <= 0:
        raise ValueError("holding_days must be positive.")
    if max_wait_days < 0:
        raise ValueError("max_wait_days must be non-negative.")

    required_df = ["date", price_col]
    missing_df = [c for c in required_df if c not in df.columns]
    if missing_df:
        raise ValueError(f"Missing required columns in df: {missing_df}")

    if rule == "price_above_ma20" and ma_col not in df.columns:
        raise ValueError(f"Rule '{rule}' requires column '{ma_col}' in df.")

    required_ev = ["event_date", "event_index"]
    missing_ev = [c for c in required_ev if c not in events.columns]
    if missing_ev:
        raise ValueError(f"Missing required columns in events: {missing_ev}")

    work = df.copy()
    work["date"] = pd.to_datetime(work["date"])
    work[price_col] = pd.to_numeric(work[price_col], errors="coerce")
    if ma_col in work.columns:
        work[ma_col] = pd.to_numeric(work[ma_col], errors="coerce")
    work = work.sort_values("date").reset_index(drop=True)

    rows = []

    for _, ev in events.iterrows():
        event_idx = int(ev["event_index"])
        if event_idx < 0 or event_idx >= len(work):
            continue

        # Use a common event-based holding window for fair comparison across
        # All-in, DCA, and Wait strategies.
        exit_idx = min(len(work) - 1, event_idx + holding_days)
        if exit_idx <= event_idx:
            continue

        search_start = event_idx + 1
        search_end = min(exit_idx, event_idx + max_wait_days)

        entry_idx: int | None = None
        forced_entry = False

        if search_start <= search_end:
            window = work.loc[search_start:search_end].copy()

            if rule == "price_above_ma20":
                cond = window[price_col] >= window[ma_col]
            else:
                raise ValueError(f"Unsupported rule: {rule}")

            hit = window[cond.fillna(False)]
            if not hit.empty:
                entry_idx = int(hit.index[0])

        if entry_idx is None:
            if force_entry_at_deadline:
                entry_idx = search_end
                forced_entry = True
            else:
                # No entry; skip this event by design.
                continue

        if entry_idx is None or entry_idx < event_idx or entry_idx > exit_idx:
            continue

        price_path = work.loc[event_idx:exit_idx, price_col]
        if price_path.isna().any() or len(price_path) == 0:
            continue

        entry_price = float(work.loc[entry_idx, price_col])
        exit_price = float(work.loc[exit_idx, price_col])
        if not np.isfinite(entry_price) or entry_price <= 0:
            continue

        entry_offset = entry_idx - event_idx
        nav_path = _simulate_wait_nav_path(
            price_path=price_path,
            entry_offset=entry_offset,
            initial_cash=1.0,
        )
        if len(nav_path) == 0:
            continue

        strategy_max_drawdown = _compute_nav_drawdown(nav_path)
        market_max_drawdown = _compute_path_drawdown(price_path)

        total_return = float(nav_path.iloc[-1] / nav_path.iloc[0] - 1.0)
        annualized_return = float(
            (1.0 + total_return) ** (252 / holding_days) - 1.0)

        row = {
            "event_date": pd.to_datetime(work.loc[event_idx, "date"]),
            "event_index": event_idx,
            "strategy": f"wait_{rule}",
            "entry_date": pd.to_datetime(work.loc[entry_idx, "date"]),
            "exit_date": pd.to_datetime(work.loc[exit_idx, "date"]),
            "entry_index": entry_idx,
            "exit_index": exit_idx,
            "holding_days": int(holding_days),
            "wait_days": int(entry_offset),
            "entered": True,
            "entry_price": entry_price,
            "avg_entry_price": entry_price,
            "exit_price": exit_price,
            "total_return": total_return,
            "annualized_return": annualized_return,
            # Keep backward-compatible column name, but it is now strategy NAV drawdown.
            "post_entry_max_drawdown": float(strategy_max_drawdown),
            "strategy_max_drawdown": float(strategy_max_drawdown),
            "post_entry_market_drawdown": float(market_max_drawdown),
            "n_buys": 1,
            "rule": rule,
            "max_wait_days": int(max_wait_days),
            "forced_entry": bool(forced_entry),
        }

        for col in ["threshold", "drawdown", "rolling_peak", "close"]:
            if col in ev.index:
                row[col] = ev[col]

        rows.append(row)

    return pd.DataFrame(rows)
