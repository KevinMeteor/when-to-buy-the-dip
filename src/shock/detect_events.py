"""
Define shock events

"""
from __future__ import annotations

from typing import Iterable

import pandas as pd


def _validate_event_inputs(
    df: pd.DataFrame,
    thresholds: Iterable[float],
    min_gap_days: int,
    drawdown_col: str,
) -> None:
    if df is None:
        raise ValueError("Input df is None.")
    if "date" not in df.columns:
        raise ValueError("Input DataFrame must contain 'date'.")
    if drawdown_col not in df.columns:
        raise ValueError(
            f"Input DataFrame must contain the specified drawdown column '{drawdown_col}'. "
            f"Run compute_drawdown() first."
        )
    if min_gap_days < 0:
        raise ValueError("min_gap_days must be >= 0.")

    thresholds = list(thresholds)
    if len(thresholds) == 0:
        raise ValueError("thresholds must not be empty.")
    if any(t >= 0 for t in thresholds):
        raise ValueError(
            "All thresholds should be negative values, e.g. -0.05, -0.10.")


# def detect_drawdown_events(
#     df: pd.DataFrame,
#     thresholds: list[float],
#     min_gap_days: int = 20,
#     drawdown_col: str = "drawdown",
#     peak_col: str = "rolling_peak",
#     price_col: str = "close",
# ) -> pd.DataFrame:
#     """
#     Detect drawdown shock events using a chosen drawdown column.

#     Event definition
#     ----------------
#     For each threshold, an event is recorded on the first day when:
#     - current drawdown <= threshold
#     - previous day's drawdown > threshold
#     - and the event is at least min_gap_days away from the last event
#       of the same threshold
#     # and the event is at least min_gap_days away from the last event
#     # of the same threshold.

#     Parameters
#     ----------
#     df : pd.DataFrame
#         Must contain ['date', 'close', 'drawdown', 'rolling_peak'].
#     thresholds : list[float]
#         Negative drawdown thresholds, e.g. [-0.05, -0.10, -0.15]
#     min_gap_days : int
#         Minimum number of trading rows between two events for the same threshold.

#     Returns
#     -------
#     pd.DataFrame
#         Columns:
#         ['event_date', 'event_index', 'threshold', 'close', 'drawdown', 'rolling_peak']
#     """
#     _validate_event_inputs(df, thresholds, min_gap_days, drawdown_col)

#     # required_cols = ["date", "close", "drawdown", "rolling_peak"]
#     required_cols = ["date", price_col, drawdown_col, peak_col]

#     missing = [c for c in required_cols if c not in df.columns]
#     if missing:
#         raise ValueError(f"Missing required columns: {missing}")

#     work = df.copy().reset_index(drop=True)
#     work = work.sort_values("date").reset_index(drop=True)

#     work = work[work[drawdown_col].notna()].copy().reset_index(drop=True)
#     # work = df.copy()
#     # work["date"] = pd.to_datetime(work["date"])
#     # work = work.sort_values("date").reset_index(drop=True)

#     work = work[work[drawdown_col].notna()].copy()

#     events = []

#     for threshold in sorted(thresholds):
#         last_event_idx = -10**9

#         prev_drawdown = work["drawdown"].shift(1)

#         crossed_today = (work["drawdown"] <= threshold) & (
#             prev_drawdown.isna() | (prev_drawdown > threshold)
#         )

#         candidate_idx = work.index[crossed_today].tolist()

#         for idx in candidate_idx:
#             if idx - last_event_idx < min_gap_days:
#                 continue

#             row = work.loc[idx]
#             events.append(
#                 {
#                     "event_date": row["date"],
#                     "event_index": int(idx),
#                     "threshold": float(threshold),
#                     # "close": float(row["close"]),
#                     "close": float(row[price_col]),
#                     # "drawdown": float(row["drawdown"]),
#                     "drawdown": float(row[drawdown_col]),
#                     # "rolling_peak": float(row["rolling_peak"]),
#                     "rolling_peak": float(row[peak_col]),
#                 }
#             )
#             last_event_idx = idx

#     events_df = pd.DataFrame(events)

#     if events_df.empty:
#         return pd.DataFrame(
#             columns=[
#                 "event_date",
#                 "event_index",
#                 "threshold",
#                 "close",
#                 "drawdown",
#                 "rolling_peak",
#             ]
#         )

#     events_df = events_df.sort_values(
#         ["event_date", "threshold"]).reset_index(drop=True)
#     return events_df

def detect_drawdown_events(
    df: pd.DataFrame,
    thresholds: list[float],
    min_gap_days: int = 20,
    drawdown_col: str = "drawdown",
    peak_col: str = "rolling_peak",
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Detect drawdown shock events using a chosen drawdown column.

    Event definition
    ----------------
    For each threshold, an event is recorded on the first day when:
    - current drawdown <= threshold
    - previous day's drawdown > threshold
    - and the event is at least min_gap_days away from the last event
      of the same threshold
    """
    _validate_event_inputs(df, thresholds, min_gap_days, drawdown_col)

    required_cols = ["date", price_col, drawdown_col, peak_col]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    work = df.copy()
    work["date"] = pd.to_datetime(work["date"])
    work = work.sort_values("date").reset_index(drop=True)

    # keep original row positions from the sorted df
    work = work[work[drawdown_col].notna()].copy()

    events = []

    for threshold in sorted(thresholds):
        last_event_idx = -10**9

        prev_drawdown = work[drawdown_col].shift(1)

        crossed_today = (work[drawdown_col] <= threshold) & (
            prev_drawdown.isna() | (prev_drawdown > threshold)
        )

        candidate_idx = work.index[crossed_today].tolist()

        for idx in candidate_idx:
            if idx - last_event_idx < min_gap_days:
                continue

            row = work.loc[idx]
            events.append(
                {
                    "event_date": row["date"],
                    # this now matches sorted df row position
                    "event_index": int(idx),
                    "threshold": float(threshold),
                    "close": float(row[price_col]),
                    "drawdown": float(row[drawdown_col]),
                    "rolling_peak": float(row[peak_col]),
                }
            )
            last_event_idx = idx

    events_df = pd.DataFrame(events)

    if events_df.empty:
        return pd.DataFrame(
            columns=[
                "event_date",
                "event_index",
                "threshold",
                "close",
                "drawdown",
                "rolling_peak",
            ]
        )

    events_df = events_df.sort_values(
        ["event_date", "threshold"]).reset_index(drop=True)
    return events_df


def detect_single_day_shocks(
    df: pd.DataFrame,
    return_threshold: float = -0.03,
    min_gap_days: int = 20,
) -> pd.DataFrame:
    """
    Detect large negative single-day return events.

    Event definition
    ----------------
    ret <= return_threshold and sufficiently separated from prior event.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain ['date', 'close', 'ret']
    return_threshold : float
        Negative simple return threshold, e.g. -0.03
    min_gap_days : int
        Minimum row gap between events

    Returns
    -------
    pd.DataFrame
    """
    required = ["date", "close", "ret"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if return_threshold >= 0:
        raise ValueError("return_threshold should be negative, e.g. -0.03.")
    if min_gap_days < 0:
        raise ValueError("min_gap_days must be >= 0.")

    work = df.copy().reset_index(drop=True)
    work = work.sort_values("date").reset_index(drop=True)

    candidate_idx = work.index[work["ret"] <= return_threshold].tolist()
    events = []
    last_event_idx = -10**9

    for idx in candidate_idx:
        if idx - last_event_idx < min_gap_days:
            continue

        row = work.loc[idx]
        events.append(
            {
                "event_date": row["date"],
                "event_index": int(idx),
                "shock_type": "single_day",
                "return_threshold": float(return_threshold),
                "close": float(row["close"]),
                "ret": float(row["ret"]),
            }
        )
        last_event_idx = idx

    events_df = pd.DataFrame(events)

    if events_df.empty:
        return pd.DataFrame(
            columns=[
                "event_date",
                "event_index",
                "shock_type",
                "return_threshold",
                "close",
                "ret",
            ]
        )

    return events_df.sort_values("event_date").reset_index(drop=True)
