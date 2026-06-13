"""

Module: forward_returns.py
Description:
    This module provides a function to compute forward returns for a set of events based on price data.
    The main function, compute_forward_returns, takes a price DataFrame, an events DataFrame, and a list of time horizons, and returns a DataFrame with forward returns for each event and horizon.
    The function is designed to be robust and can handle cases where the event dates do not exactly match the price data dates. It also includes a fallback implementation that can be used if a project-level function is unavailable.
    The forward return is calculated as (price at future_date / price at event_date) - 1.0, where future_date is determined by adding the specified horizon to the event_date.
    The output DataFrame includes the event_date, threshold (if available), horizon, future_date, and forward_return for each event and horizon combination.

"""


from __future__ import annotations

import numpy as np
import pandas as pd

def pct(x, digits=2):
    """Format a decimal return as a percentage string."""
    if pd.isna(x):
        return "N/A"
    return f"{x:.{digits}%}"


def num(x, digits=2):
    """Format a number safely."""
    if pd.isna(x):
        return "N/A"
    return f"{x:,.{digits}f}"


def get_col(df, candidates):
    """Return the first existing column name from a list of candidates."""
    for c in candidates:
        if c in df.columns:
            return c
    return None


def ensure_event_date(df_like):
    """Standardize the event date column name to event_date."""
    out = df_like.copy()
    if "event_date" not in out.columns:
        date_col = get_col(out, ["date", "shock_date", "signal_date"])
        if date_col is None:
            raise KeyError("Cannot find event date column. Expected event_date, date, shock_date, or signal_date.")
        out = out.rename(columns={date_col: "event_date"})
    out["event_date"] = pd.to_datetime(out["event_date"])
    return out


def compute_forward_returns_fallback(df, events, horizons, price_col="close"):
    """
    Fallback forward-return calculator if project-level function is unavailable.
    
    Parameters:
    ----------
    df : pd.DataFrame 
        Data with price column, must contain a date column and a price column
    events : pd.DataFrame 
        Data with event dates (must have event_date column or similar)
    horizons : list
        List of time horizons (in the same units as the date column, e.g. days)
    price_col : str
        Name of the price column in df. Default: "close"


    Returns:
    ----------
    pd.DataFrame with columns:
        - event_date : the date of the event
        - threshold : the threshold value associated with the event (if available, otherwise NaN)
        - horizon : the time horizon for the forward return
        - future_date : the date corresponding to the forward return horizon, i.e. future_date = event_date + horizon
        - forward_return : the computed forward return over the horizon, i.e. forward_return = (price at future_date / price at event_date) - 1.0

    
    """
    px = df.copy()
    px["date"] = pd.to_datetime(px["date"])
    px = px.sort_values("date").reset_index(drop=True)
    events2 = ensure_event_date(events)

    rows = []
    # index of event and  df may be different frequency, so we find the position of the event date in the price data
    for _, event in events2.iterrows():
        event_date = pd.to_datetime(event["event_date"])
        pos = px["date"].searchsorted(event_date, side="left") 
        if pos >= len(px):
            continue

        entry_price = px.loc[pos, price_col]
        entry_date = px.loc[pos, "date"]

        for h in horizons:
            future_pos = pos + int(h)
            if future_pos >= len(px):
                fwd_ret = np.nan
                future_date = pd.NaT
            else:
                future_price = px.loc[future_pos, price_col]
                future_date = px.loc[future_pos, "date"]
                fwd_ret = future_price / entry_price - 1.0

            rows.append({
                "event_date": entry_date,
                "threshold": event.get("threshold", default=np.nan), # If the key is not found, the default will be used.
                "horizon": int(h),
                "future_date": future_date,
                "forward_return": fwd_ret,
            })

    return pd.DataFrame(rows)
