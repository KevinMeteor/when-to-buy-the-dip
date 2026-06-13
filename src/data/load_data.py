"""
Download and load financial data for analysis.

"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd
import yfinance as yf

from config.settings import RAW_DATA_DIR, USE_YFINANCE_CACHE, CACHE_AS_CSV


def _build_cache_path(ticker: str, start: str, end: Optional[str]) -> Path:
    """
    Build a deterministic cache file path for Yahoo Finance downloads.
    """
    safe_ticker = ticker.replace("^", "").replace("/", "_").replace("=", "_")
    end_str = end if end is not None else "latest"
    filename = f"{safe_ticker}_{start}_to_{end_str}.csv"
    return RAW_DATA_DIR / filename


# def _standardize_yfinance_columns(df: pd.DataFrame) -> pd.DataFrame:
#     """
#     Convert Yahoo Finance output columns to lowercase standardized names.
#     """
#     if df.empty:
#         raise ValueError("Downloaded DataFrame is empty.")

#     df = df.copy()

#     # Flatten multi-index columns if present
#     if isinstance(df.columns, pd.MultiIndex):
#         df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]

#     rename_map = {
#         "Date": "date",
#         "Open": "open",
#         "High": "high",
#         "Low": "low",
#         "Close": "close",
#         "Adj Close": "adj_close",
#         "Volume": "volume",
#     }
#     df = df.rename(columns=rename_map)

#     expected_cols = ["open", "high", "low", "close", "volume"]
#     missing = [col for col in expected_cols if col not in df.columns]
#     if missing:
#         raise ValueError(f"Missing required price columns: {missing}")

#     # Ensure date is explicit column before indexing
#     if "date" not in df.columns:
#         df = df.reset_index()
#         df = df.rename(columns={"index": "date"})
#         if "date" not in df.columns:
#             raise ValueError(
#                 "Could not identify date column after reset_index().")

#     df["date"] = pd.to_datetime(df["date"])
#     df = df.sort_values("date").reset_index(drop=True)

#     # If adj_close missing (e.g. auto_adjust=True), duplicate close
#     if "adj_close" not in df.columns:
#         df["adj_close"] = df["close"]

#     # Keep standard column order if available
#     ordered_cols = ["date", "open", "high",
#                     "low", "close", "adj_close", "volume"]
#     remaining_cols = [c for c in df.columns if c not in ordered_cols]
#     df = df[ordered_cols + remaining_cols]

#     return df


def _standardize_yfinance_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert Yahoo Finance output columns to lowercase standardized names.
    Handles:
    - normal columns
    - DatetimeIndex / Date index
    - reset_index() producing Date / Datetime / index columns
    - possible MultiIndex columns from yfinance
    """
    if df is None or df.empty:
        raise ValueError("Downloaded DataFrame is empty.")

    df = df.copy()

    # 1) Flatten MultiIndex columns if present
    if isinstance(df.columns, pd.MultiIndex):
        flattened = []
        for col in df.columns:
            if isinstance(col, tuple):
                parts = [str(x) for x in col if x is not None and str(x) != ""]
                flattened.append("_".join(parts))
            else:
                flattened.append(str(col))
        df.columns = flattened
    else:
        df.columns = [str(c) for c in df.columns]

    # 2) If date is in index, reset it first
    if "date" not in [c.lower() for c in df.columns]:
        df = df.reset_index()

    # 3) Normalize column names
    df.columns = [str(c).strip() for c in df.columns]

    rename_map = {}
    for col in df.columns:
        col_lower = col.lower()

        # detect date-like columns
        if col_lower in {"date", "datetime"}:
            rename_map[col] = "date"
        elif col_lower == "index":
            # sometimes reset_index creates generic "index"
            rename_map[col] = "date"

        # detect OHLCV columns (including flattened names like Close_0050.TW)
        elif col_lower.startswith("open"):
            rename_map[col] = "open"
        elif col_lower.startswith("high"):
            rename_map[col] = "high"
        elif col_lower.startswith("low"):
            rename_map[col] = "low"
        elif col_lower.startswith("close") and "adj" not in col_lower:
            rename_map[col] = "close"
        elif ("adj close" in col_lower) or ("adj_close" in col_lower) or col_lower.startswith("adjclose"):
            rename_map[col] = "adj_close"
        elif col_lower.startswith("volume"):
            rename_map[col] = "volume"

    df = df.rename(columns=rename_map)

    # 4) If date still not found, try to infer the first datetime-like column
    if "date" not in df.columns:
        for col in df.columns:
            try:
                converted = pd.to_datetime(df[col], errors="coerce")
                if converted.notna().sum() >= max(3, int(len(df) * 0.8)):
                    df["date"] = converted
                    break
            except Exception:
                pass

    if "date" not in df.columns:
        raise ValueError(
            f"Could not identify date column. Available columns: {list(df.columns)}"
        )

    # 5) Parse and sort date
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)

    # 6) Keep only first occurrence if duplicate standardized names exist
    df = df.loc[:, ~df.columns.duplicated()].copy()

    # 7) Validate required columns
    expected_cols = ["open", "high", "low", "close", "volume"]
    missing = [col for col in expected_cols if col not in df.columns]
    if missing:
        raise ValueError(
            f"Missing required price columns: {missing}. Available columns: {list(df.columns)}"
        )

    # 8) If adj_close missing, duplicate close
    if "adj_close" not in df.columns:
        df["adj_close"] = df["close"]

    # 9) Standard column order
    ordered_cols = ["date", "open", "high",
                    "low", "close", "adj_close", "volume"]
    remaining_cols = [c for c in df.columns if c not in ordered_cols]
    df = df[ordered_cols + remaining_cols]

    return df


def load_price_data(
    ticker: str,
    start: str,
    end: Optional[str] = None,
    auto_adjust: bool = False,
    use_cache: bool = USE_YFINANCE_CACHE,
) -> pd.DataFrame:
    """
    Download daily OHLCV data from Yahoo Finance and return a clean DataFrame.

    Parameters
    ----------
    ticker : str
        Asset ticker, e.g. '0050.TW', 'SPY', '^TWII'
    start : str
        Start date in YYYY-MM-DD
    end : str | None
        End date in YYYY-MM-DD or None for latest available
    auto_adjust : bool
        Whether yfinance should auto-adjust prices
    use_cache : bool
        Whether to reuse previously saved raw CSV data

    Returns
    -------
    pd.DataFrame
        DataFrame with standardized columns:
        ['date', 'open', 'high', 'low', 'close', 'adj_close', 'volume']
    """
    cache_path = _build_cache_path(ticker, start, end)

    if use_cache and cache_path.exists():
        df = pd.read_csv(cache_path, parse_dates=["date"])
        return df.sort_values("date").reset_index(drop=True)

    df = yf.download(
        ticker,
        start=start,
        end=end,
        auto_adjust=auto_adjust,
        progress=False,
    )

    if df is None or df.empty:
        raise ValueError(
            f"No data downloaded for ticker={ticker}, start={start}, end={end}."
        )

    df = _standardize_yfinance_columns(df)

    if use_cache and CACHE_AS_CSV:
        df.to_csv(cache_path, index=False)

    return df


def load_price_data_from_csv(csv_path: str | Path) -> pd.DataFrame:
    """
    Load local price data from CSV and standardize basic structure.

    The CSV should at least contain:
    - date
    - open
    - high
    - low
    - close
    - volume

    Returns
    -------
    pd.DataFrame
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)

    # Normalize lower-case column names
    df.columns = [str(c).strip().lower() for c in df.columns]

    required = {"date", "open", "high", "low", "close", "volume"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV missing required columns: {sorted(missing)}")

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    if "adj_close" not in df.columns:
        df["adj_close"] = df["close"]

    ordered_cols = ["date", "open", "high",
                    "low", "close", "adj_close", "volume"]
    remaining_cols = [c for c in df.columns if c not in ordered_cols]
    df = df[ordered_cols + remaining_cols]

    return df


if __name__ == "__main__":
    import yfinance as yf
    import pandas as pd

    raw = yf.download("0050.TW", start="2008-01-01", end="2026-03-31", progress=False)
    print(type(raw))
    print(raw.head())
    print(raw.columns)
    print(raw.index[:5])
    print("index name =", raw.index.name)