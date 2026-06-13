"""
Recovery time analysis functions for financial data. This includes:
- compute_recovery_time: For each event, compute whether and when price recovers to pre
  shock peak.
  
recovery analysis 的核心
"""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd


# def compute_recovery_time(
#     df: pd.DataFrame,
#     events: pd.DataFrame,
#     max_horizon: int = 504,
#     price_col: str = "close",
#     peak_col: str = "rolling_peak",
# ) -> pd.DataFrame:
#     """
#     Compute whether and when each shock event recovers to its pre-shock peak.

#     Recovery definition
#     -------------------
#     Starting from the event date, find the first future day within max_horizon
#     such that price >= pre-shock peak price.
    
    

#     Parameters
#     ----------
#     df : pd.DataFrame
#         Must contain:
#         - date
#         - price_col
#         - peak_col
#     events : pd.DataFrame
#         Must contain:
#         - event_date
#         - event_index
#         and optionally threshold / drawdown / rolling_peak
#     max_horizon : int
#         Maximum number of trading days to search for recovery
#     price_col : str
#         Price column used for recovery check
#     peak_col : str
#         Column representing pre-shock cumulative peak

#     Returns
#     -------
#     pd.DataFrame
#         Columns include:
#         - event_date
#         - event_index
#         - threshold (if available)
#         - drawdown (if available)
#         - peak_price_before_event
#         - recovered
#         - recovery_days
#         - recovery_date
#         - max_horizon
#         - censored
#     """
#     required_df_cols = ["date", price_col, peak_col]
#     missing_df = [c for c in required_df_cols if c not in df.columns]
#     if missing_df:
#         raise ValueError(f"Missing required columns in df: {missing_df}")

#     required_event_cols = ["event_date", "event_index"]
#     missing_ev = [c for c in required_event_cols if c not in events.columns]
#     if missing_ev:
#         raise ValueError(f"Missing required columns in events: {missing_ev}")

#     work = df.copy().reset_index(drop=True)
#     work = work.sort_values("date").reset_index(drop=True)

#     price = pd.to_numeric(work[price_col], errors="coerce")
#     if price.isna().any():
#         raise ValueError(
#             f"Column '{price_col}' contains missing or non-numeric values.")

#     peak = pd.to_numeric(work[peak_col], errors="coerce")
#     if peak.isna().any():
#         raise ValueError(
#             f"Column '{peak_col}' contains missing or non-numeric values.")

#     rows = []

#     for _, ev in events.iterrows():
#         event_idx = int(ev["event_index"])
#         event_date = pd.to_datetime(ev["event_date"])

#         if event_idx < 0 or event_idx >= len(work):
#             continue

#         peak_price_before_event = float(work.loc[event_idx, peak_col])

#         search_start = event_idx + 1
#         search_end = min(len(work) - 1, event_idx + max_horizon)

#         recovered = False
#         recovery_days = np.nan
#         recovery_date = pd.NaT

#         if search_start <= search_end:
#             future_slice = work.loc[search_start:search_end, [
#                 "date", price_col]].copy()
#             hit = future_slice[future_slice[price_col]
#                                >= peak_price_before_event]

#             if not hit.empty:
#                 first_hit = hit.iloc[0]
#                 recovered = True
#                 recovery_date = pd.to_datetime(first_hit["date"])
#                 recovery_idx = int(hit.index[0])
#                 recovery_days = recovery_idx - event_idx

#         row = {
#             "event_date": event_date,
#             "event_index": event_idx,
#             "peak_price_before_event": peak_price_before_event,
#             "recovered": bool(recovered),
#             "recovery_days": recovery_days,
#             "recovery_date": recovery_date,
#             "max_horizon": int(max_horizon),
#             "censored": not recovered,
#         }

#         for col in ["threshold", "drawdown", "rolling_peak", "close"]:
#             if col in ev.index:
#                 row[col] = ev[col]

#         rows.append(row)

#     out = pd.DataFrame(rows)

#     if out.empty:
#         return pd.DataFrame(
#             columns=[
#                 "event_date",
#                 "event_index",
#                 "peak_price_before_event",
#                 "recovered",
#                 "recovery_days",
#                 "recovery_date",
#                 "max_horizon",
#                 "censored",
#             ]
#         )

#     sort_cols = ["event_date"]
#     if "threshold" in out.columns:
#         sort_cols = ["threshold", "event_date"]

#     return out.sort_values(sort_cols).reset_index(drop=True)

def compute_recovery_time(
    df: pd.DataFrame,
    events: pd.DataFrame,
    max_horizon: int = 504,
    price_col: str = "close",
    peak_col: str = "rolling_peak",
) -> pd.DataFrame:
    """
    Compute whether and when each rolling drawdown event recovers to its reference peak.

    Recovery is defined relative to the peak_col value at the event date.
    When peak_col='rolling_peak', this means recovery back to the rolling peak
    available at the event date, not the all-time historical peak.
    """
    required_df_cols = ["date", price_col, peak_col]
    missing_df = [c for c in required_df_cols if c not in df.columns]
    if missing_df:
        raise ValueError(f"Missing required columns in df: {missing_df}")

    required_event_cols = ["event_date", "event_index"]
    missing_ev = [c for c in required_event_cols if c not in events.columns]
    if missing_ev:
        raise ValueError(f"Missing required columns in events: {missing_ev}")

    work = df.copy()
    work["date"] = pd.to_datetime(work["date"])
    work = work.sort_values("date").reset_index(drop=True)

    work[price_col] = pd.to_numeric(work[price_col], errors="coerce")
    work[peak_col] = pd.to_numeric(work[peak_col], errors="coerce")

    if work[price_col].isna().any():
        raise ValueError(f"Column '{price_col}' contains missing or non-numeric values.")

    rows = []

    for _, ev in events.iterrows():
        event_idx = int(ev["event_index"])

        if event_idx < 0 or event_idx >= len(work):
            continue

        event_date = pd.to_datetime(work.loc[event_idx, "date"])
        peak_price_before_event = work.loc[event_idx, peak_col]

        # rolling peak at event date must be valid
        if pd.isna(peak_price_before_event):
            continue

        peak_price_before_event = float(peak_price_before_event)

        search_start = event_idx + 1
        search_end = min(len(work) - 1, event_idx + max_horizon)

        recovered = False
        recovery_days = np.nan
        recovery_date = pd.NaT

        if search_start <= search_end:
            future_slice = work.loc[search_start:search_end, ["date", price_col]].copy()
            future_slice = future_slice[future_slice[price_col].notna()]

            hit = future_slice[future_slice[price_col] >= peak_price_before_event]

            if not hit.empty:
                first_hit = hit.iloc[0]
                recovered = True
                recovery_date = pd.to_datetime(first_hit["date"])
                recovery_idx = int(hit.index[0])
                recovery_days = recovery_idx - event_idx

        row = {
            "event_date": event_date,
            "event_index": event_idx,
            "peak_price_before_event": peak_price_before_event,
            "recovered": bool(recovered),
            "recovery_days": recovery_days,
            "recovery_date": recovery_date,
            "max_horizon": int(max_horizon),
            "censored": not recovered,
        }

        for col in ["threshold", "drawdown", "rolling_peak", "close"]:
            if col in ev.index:
                row[col] = ev[col]

        rows.append(row)

    out = pd.DataFrame(rows)

    if out.empty:
        return pd.DataFrame(
            columns=[
                "event_date",
                "event_index",
                "peak_price_before_event",
                "recovered",
                "recovery_days",
                "recovery_date",
                "max_horizon",
                "censored",
            ]
        )

    sort_cols = ["event_date"]
    if "threshold" in out.columns:
        sort_cols = ["threshold", "event_date"]

    return out.sort_values(sort_cols).reset_index(drop=True)

def build_recovery_path_labels(
    recovery_df: pd.DataFrame,
    max_horizon: int = 504,
    bins: Optional[list[int]] = None,
) -> pd.DataFrame:
    """
    Label recovery speed into coarse buckets.

    Default bins:
    - <=20d
    - 21-60d
    - 61-120d
    - 121-252d
    - >252d / not recovered
    """
    if "recovery_days" not in recovery_df.columns or "recovered" not in recovery_df.columns:
        raise ValueError(
            "recovery_df must contain 'recovery_days' and 'recovered'.")

    df = recovery_df.copy()

    if bins is None:
        bins = [20, 60, 120, 252]
        if max_horizon > 252:
            bins.append(max_horizon)

    labels = []
    for _, row in df.iterrows():
        if not row["recovered"] or pd.isna(row["recovery_days"]):
            labels.append("not_recovered")
            continue

        d = int(row["recovery_days"])
        if d <= bins[0]:
            labels.append(f"<= {bins[0]}d")
        elif d <= bins[1]:
            labels.append(f"{bins[0]+1}-{bins[1]}d")
        elif d <= bins[2]:
            labels.append(f"{bins[1]+1}-{bins[2]}d")
        elif d <= bins[3]:
            labels.append(f"{bins[2]+1}-{bins[3]}d")
        elif len(bins) > 4 and d <= bins[4]:
            labels.append(f"{bins[3]+1}-{bins[4]}d")
        else:
            labels.append(f"> {bins[3]}d")

    df["recovery_bucket"] = labels # recovery time intervals as categorical labels
    
    return df
