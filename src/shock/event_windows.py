"""
Take forward returns after events.

"""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd


def compute_forward_returns(
    df: pd.DataFrame,
    events: pd.DataFrame,
    horizons: Iterable[int],
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Compute forward returns for each event and each horizon.

    Forward return at horizon h:
        price[t + h] / price[t] - 1

    Parameters
    ----------
    df : pd.DataFrame
        Must contain ['date', price_col]
    events : pd.DataFrame
        Must contain ['event_date', 'event_index']
    horizons : iterable[int]
        Example: [5, 20, 60, 120, 252]
    price_col : str
        Price column to use, typically 'close' or 'adj_close'

    Returns
    -------
    pd.DataFrame
        Long-format table with columns:
        [
            'event_date', 'event_index', 'threshold',
            'horizon', 'entry_price', 'future_price',
            'forward_return', 'future_date'
        ]
    """
    if "date" not in df.columns:
        raise ValueError("Input DataFrame must contain 'date'.")
    if price_col not in df.columns:
        raise ValueError(f"price_col '{price_col}' not found in df.")
    if "event_index" not in events.columns or "event_date" not in events.columns:
        raise ValueError("events must contain 'event_index' and 'event_date'.")

    # work = df.copy().reset_index(drop=True)
    # work = df.reset_index().rename(columns={"index": "date"}).copy()
    # work = work.sort_values("date").reset_index(drop=True)
    work = df.copy()
    work["date"] = pd.to_datetime(work["date"])
    work = work.sort_values("date").reset_index(drop=True)

    price = pd.to_numeric(work[price_col], errors="coerce")
    if price.isna().any():
        raise ValueError(
            f"Column '{price_col}' contains missing or non-numeric values.")

    horizons = list(horizons)
    if len(horizons) == 0:
        raise ValueError("horizons must not be empty.")
    if any(h <= 0 for h in horizons):
        raise ValueError("All horizons must be positive integers.")

    records = []

    for _, ev in events.iterrows():
        event_idx = int(ev["event_index"])
        # event_date = pd.to_datetime(ev["event_date"])
        event_date = pd.to_datetime(work.loc[event_idx, "date"])

        if event_idx < 0 or event_idx >= len(work):
            continue

        entry_price = float(work.loc[event_idx, price_col])

        for h in horizons:
            future_idx = event_idx + int(h)

            if future_idx >= len(work):
                future_price = np.nan
                future_date = pd.NaT
                fwd_ret = np.nan
            else:
                future_price = float(work.loc[future_idx, price_col])
                future_date = pd.to_datetime(work.loc[future_idx, "date"])
                fwd_ret = future_price / entry_price - 1.0

            record = {
                "event_date": event_date,
                "event_index": event_idx,
                "horizon": int(h),
                "entry_price": entry_price,
                "future_price": future_price,
                "future_date": future_date,
                "forward_return": fwd_ret,
            }

            # keep extra metadata if present
            for col in ["threshold", "drawdown", "rolling_peak", "close"]:
                if col in ev.index:
                    record[col] = ev[col]

            records.append(record)

    out = pd.DataFrame(records)

    if out.empty:
        base_cols = [
            "event_date",
            "event_index",
            "horizon",
            "entry_price",
            "future_price",
            "future_date",
            "forward_return",
        ]
        return pd.DataFrame(columns=base_cols)

    sort_cols = ["event_date", "horizon"]
    if "threshold" in out.columns:
        sort_cols = ["threshold", "event_date", "horizon"]

    return out.sort_values(sort_cols).reset_index(drop=True)


def extract_event_window_paths(
    df: pd.DataFrame,
    events: pd.DataFrame,
    pre_days: int = 20,
    post_days: int = 120,
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Extract relative price paths around each event.

    The event day is day_rel = 0 and event_relative_price = 1.0.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain ['date', price_col]
    events : pd.DataFrame
        Must contain ['event_date', 'event_index']
    pre_days : int
        Number of trading days before event
    post_days : int
        Number of trading days after event
    price_col : str
        Price column

    Returns
    -------
    pd.DataFrame
        Long-format table:
        [
            'event_date', 'event_index', 'day_rel',
            'date', 'price', 'event_relative_price'
        ]
        plus metadata like threshold if available
    """
    if "date" not in df.columns:
        raise ValueError("Input DataFrame must contain 'date'.")
    if price_col not in df.columns:
        raise ValueError(f"price_col '{price_col}' not found in df.")
    if "event_index" not in events.columns or "event_date" not in events.columns:
        raise ValueError("events must contain 'event_index' and 'event_date'.")
    if pre_days < 0 or post_days < 0:
        raise ValueError("pre_days and post_days must be >= 0.")

    work = df.copy().reset_index(drop=True)
    work = work.sort_values("date").reset_index(drop=True)

    records = []

    for _, ev in events.iterrows():
        event_idx = int(ev["event_index"])

        if event_idx < 0 or event_idx >= len(work):
            continue

        start_idx = max(0, event_idx - pre_days)
        end_idx = min(len(work) - 1, event_idx + post_days)

        base_price = float(work.loc[event_idx, price_col])
        event_date = pd.to_datetime(ev["event_date"])

        for idx in range(start_idx, end_idx + 1):
            price = float(work.loc[idx, price_col])
            rec = {
                "event_date": event_date,
                "event_index": event_idx,
                "day_rel": int(idx - event_idx),
                "date": pd.to_datetime(work.loc[idx, "date"]),
                "price": price,
                "event_relative_price": price / base_price,
            }

            for col in ["threshold", "drawdown", "rolling_peak", "close"]:
                if col in ev.index:
                    rec[col] = ev[col]

            records.append(rec)

    out = pd.DataFrame(records)

    if out.empty:
        return pd.DataFrame(
            columns=[
                "event_date",
                "event_index",
                "day_rel",
                "date",
                "price",
                "event_relative_price",
            ]
        )

    sort_cols = ["event_date", "day_rel"]
    if "threshold" in out.columns:
        sort_cols = ["threshold", "event_date", "day_rel"]

    return out.sort_values(sort_cols).reset_index(drop=True)


def compute_baseline_forward_returns(
    df: pd.DataFrame,
    horizons: Iterable[int],
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Compute unconditional forward returns for every day.
    Useful later for comparing event vs non-event baseline.

    Returns
    -------
    pd.DataFrame
        Columns: ['date', 'horizon', 'entry_price', 'future_price', 'forward_return']
    """
    if "date" not in df.columns:
        raise ValueError("Input DataFrame must contain 'date'.")
    if price_col not in df.columns:
        raise ValueError(f"price_col '{price_col}' not found in df.")

    work = df.copy().reset_index(drop=True)
    work = work.sort_values("date").reset_index(drop=True)

    horizons = list(horizons)
    if len(horizons) == 0:
        raise ValueError("horizons must not be empty.")
    if any(h <= 0 for h in horizons):
        raise ValueError("All horizons must be positive integers.")

    records = []

    for idx in range(len(work)):
        entry_price = float(work.loc[idx, price_col])
        entry_date = pd.to_datetime(work.loc[idx, "date"])

        for h in horizons:
            future_idx = idx + int(h)

            if future_idx >= len(work):
                future_price = np.nan
                future_date = pd.NaT
                fwd_ret = np.nan
            else:
                future_price = float(work.loc[future_idx, price_col])
                future_date = pd.to_datetime(work.loc[future_idx, "date"])
                fwd_ret = future_price / entry_price - 1.0

            records.append(
                {
                    "date": entry_date,
                    "index": idx,
                    "horizon": int(h),
                    "entry_price": entry_price,
                    "future_price": future_price,
                    "future_date": future_date,
                    "forward_return": fwd_ret,
                }
            )

    return pd.DataFrame(records)
