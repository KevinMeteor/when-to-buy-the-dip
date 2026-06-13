from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd
import yfinance as yf

from config.settings import RAW_DATA_DIR


def _safe_cache_name(text: str) -> str:
    """
    Make ticker / file name safe for local cache.
    """
    return (
        str(text)
        .replace("^", "idx_")
        .replace("=", "_")
        .replace("/", "_")
        .replace("\\", "_")
        .replace(":", "_")
        .replace("*", "_")
        .replace("?", "_")
        .replace('"', "_")
        .replace("<", "_")
        .replace(">", "_")
        .replace("|", "_")
        .replace(" ", "_")
    )


def _build_cache_path(
    ticker: str,
    start: str,
    end: Optional[str],
    prefix: str = "data_cache",
) -> Path:
    """
    Build deterministic cache file path.

    The cache directory will be created automatically
    if it does not exist.
    """
    safe_ticker = _safe_cache_name(ticker)
    end_str = end if end is not None else "latest"

    cache_dir = RAW_DATA_DIR / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    return cache_dir / f"{prefix}_{safe_ticker}_{start}_to_{end_str}.csv"


def _read_cached_csv(cache_path: Path) -> pd.DataFrame:
    """
    Read cached CSV and robustly recover date column.
    """
    if not cache_path.exists():
        raise FileNotFoundError(f"Cache file not found: {cache_path}")

    df = pd.read_csv(cache_path)
    if df.empty:
        raise ValueError(f"Cache file is empty: {cache_path}")

    # 嘗試辨識日期欄
    possible_date_cols = [
        c for c in df.columns
        if str(c).strip().lower() in {"date", "datetime", "index", "unnamed: 0"}
    ]

    date_col = possible_date_cols[0] if possible_date_cols else df.columns[0]

    # 防呆：避免 cache 被奇怪內容覆蓋
    first_val = str(df.loc[0, date_col]).strip().lower()
    if first_val in {"ticker", "price"}:
        raise ValueError(
            f"Cache corrupted: first date cell is '{first_val}'. "
            f"Delete cache file and retry: {cache_path}"
        )

    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col]).copy()
    df = df.rename(columns={date_col: "date"})
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()

    return df.sort_values("date").reset_index(drop=True)


def _flatten_yfinance_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flatten yfinance columns, including possible MultiIndex columns.
    """
    df = df.copy()

    if isinstance(df.columns, pd.MultiIndex):
        # 常見情況：MultiIndex([('Close','0050.TW'), ...])
        flat_cols = []
        for col in df.columns:
            if isinstance(col, tuple):
                parts = [str(x) for x in col if x is not None and str(x) != ""]
                flat_cols.append("_".join(parts))
            else:
                flat_cols.append(str(col))
        df.columns = flat_cols
    else:
        df.columns = [str(c) for c in df.columns]

    return df


def _standardize_downloaded_price_df(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize raw Yahoo Finance download to:
    ['date', 'open', 'high', 'low', 'close', 'adj_close', 'volume']
    """
    if df is None or df.empty:
        raise ValueError("Downloaded DataFrame is empty.")

    df = _flatten_yfinance_columns(df)

    # 先把 index 轉成欄位
    df = df.reset_index()

    # 正規化欄名
    rename_map = {}
    for col in df.columns:
        c = str(col).strip()
        cl = c.lower()

        if cl in {"date", "datetime", "index"}:
            rename_map[col] = "date"
        elif cl.startswith("open"):
            rename_map[col] = "open"
        elif cl.startswith("high"):
            rename_map[col] = "high"
        elif cl.startswith("low"):
            rename_map[col] = "low"
        elif cl.startswith("close") and "adj" not in cl:
            rename_map[col] = "close"
        elif ("adj close" in cl) or ("adj_close" in cl) or cl.startswith("adjclose"):
            rename_map[col] = "adj_close"
        elif cl.startswith("volume"):
            rename_map[col] = "volume"

    df = df.rename(columns=rename_map)

    # 若 date 還抓不到，嘗試推斷第一個 datetime-like 欄位
    if "date" not in df.columns:
        for col in df.columns:
            converted = pd.to_datetime(df[col], errors="coerce")
            if converted.notna().sum() >= max(3, int(len(df) * 0.8)):
                df["date"] = converted
                break

    if "date" not in df.columns:
        raise ValueError(
            f"Could not identify date column. Available columns: {list(df.columns)}"
        )

    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
    df = df.dropna(subset=["date"]).copy()

    # 去掉重複欄名，只留第一個
    df = df.loc[:, ~df.columns.duplicated()].copy()

    required_cols = ["open", "high", "low", "close", "volume"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(
            f"Missing required columns after standardization: {missing}. "
            f"Available columns: {list(df.columns)}"
        )

    if "adj_close" not in df.columns:
        df["adj_close"] = df["close"]

    # 轉數值
    numeric_cols = ["open", "high", "low", "close", "adj_close", "volume"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["open", "high", "low", "close", "volume"]).copy()
    df = df.sort_values("date").reset_index(drop=True)

    ordered_cols = ["date", "open", "high",
                    "low", "close", "adj_close", "volume"]
    other_cols = [c for c in df.columns if c not in ordered_cols]

    return df[ordered_cols + other_cols]


def load_price_data(
    ticker: str,
    start: str,
    end: Optional[str] = None,
    refresh: bool = False, # 重新下載並覆蓋 cache
    use_cache: bool = True, # 是否使用 cache
    auto_adjust: bool = False, # 是否下載 auto_adjust 後的價格
) -> pd.DataFrame:
    """
    Load OHLCV daily price data for stock / ETF.

    Priority:
    1) read local cache
    2) download from Yahoo Finance
    3) save cache for next time

    Returns
    -------
    pd.DataFrame
        Columns:
        ['date', 'open', 'high', 'low', 'close', 'adj_close', 'volume']
    """
    if end is None:
        end = datetime.today().strftime("%Y-%m-%d")

    cache_path = _build_cache_path(
        ticker=ticker,
        start=start,
        end=end,
        prefix="price_cache",
    )

    # 1) read cache first
    if use_cache and cache_path.exists() and not refresh:
        print(f"Loading {ticker} from cache: {cache_path.name}")
        return _read_cached_csv(cache_path)

    # 2) download
    print(f"Downloading {ticker} from Yahoo Finance...")

    raw = yf.download(
        ticker,
        start=start,
        end=end,
        auto_adjust=auto_adjust,
        progress=False,
        threads=False,
    )

    if raw is None or raw.empty:
        # 若下載失敗但 cache 存在，可退回讀 cache
        if use_cache and cache_path.exists():
            print("Yahoo download failed. Falling back to existing cache.")
            return _read_cached_csv(cache_path)

        raise ValueError(
            f"Download failed for ticker={ticker}, start={start}, end={end}."
        )

    df = _standardize_downloaded_price_df(raw)

    # 3) save cache
    if use_cache:
        df.to_csv(cache_path, index=False)
        print(f"Saved cache: {cache_path.name}")

    return df


def load_market_close_data(
    ticker: str,
    start: str,
    end: Optional[str] = None,
    refresh: bool = False,
    use_cache: bool = True,
    auto_adjust: bool = True,
) -> pd.DataFrame:
    """
    Load external market close data only.
    Useful for VIX / oil / FX / index series.

    Returns
    -------
    pd.DataFrame
        Columns: ['date', 'close']
    """
    if end is None:
        end = datetime.today().strftime("%Y-%m-%d")

    cache_path = _build_cache_path(
        ticker=ticker,
        start=start,
        end=end,
        prefix="market_close_cache",
    )

    # 1) read cache
    if use_cache and cache_path.exists() and not refresh:
        print(f"Loading {ticker} close from cache: {cache_path.name}")
        df = _read_cached_csv(cache_path)

        # cache 可能存的是 close 或 Close
        lower_map = {c: str(c).strip().lower() for c in df.columns}
        df = df.rename(columns=lower_map)

        if "close" not in df.columns:
            raise ValueError(
                f"Cached file missing 'close' column: {cache_path}")

        df["close"] = pd.to_numeric(df["close"], errors="coerce")
        df = df.dropna(subset=["close"]).copy()
        return df[["date", "close"]].sort_values("date").reset_index(drop=True)

    # 2) download
    print(f"Downloading {ticker} close from Yahoo Finance...")

    raw = yf.download(
        ticker,
        start=start,
        end=end,
        auto_adjust=auto_adjust,
        progress=False,
        threads=False,
    )

    if raw is None or raw.empty:
        if use_cache and cache_path.exists():
            print("Yahoo download failed. Falling back to existing cache.")
            df = _read_cached_csv(cache_path)
            lower_map = {c: str(c).strip().lower() for c in df.columns}
            df = df.rename(columns=lower_map)
            if "close" not in df.columns:
                raise ValueError(
                    f"Cached file missing 'close' column: {cache_path}")
            df["close"] = pd.to_numeric(df["close"], errors="coerce")
            df = df.dropna(subset=["close"]).copy()
            return df[["date", "close"]].sort_values("date").reset_index(drop=True)

        raise ValueError(
            f"Download failed for ticker={ticker}, start={start}, end={end}."
        )

    raw = _flatten_yfinance_columns(raw).reset_index()

    rename_map = {}
    for col in raw.columns:
        cl = str(col).strip().lower()
        if cl in {"date", "datetime", "index"}:
            rename_map[col] = "date"
        elif cl.startswith("close") and "adj" not in cl:
            rename_map[col] = "close"

    raw = raw.rename(columns=rename_map)

    if "date" not in raw.columns or "close" not in raw.columns:
        raise ValueError(
            f"Could not extract date/close from downloaded data. "
            f"Columns: {list(raw.columns)}"
        )

    df = raw[["date", "close"]].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    df = df.dropna(subset=["date", "close"]).sort_values(
        "date").reset_index(drop=True)

    if use_cache:
        df.to_csv(cache_path, index=False)
        print(f"Saved cache: {cache_path.name}")

    return df


def load_price_data_from_csv(csv_path: str | Path) -> pd.DataFrame:
    """
    Load local CSV and standardize to project schema.
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)
    df.columns = [str(c).strip().lower() for c in df.columns]

    if "date" not in df.columns:
        possible_date_cols = [
            c for c in df.columns
            if c in {"datetime", "index", "unnamed: 0"}
        ]
        if possible_date_cols:
            df = df.rename(columns={possible_date_cols[0]: "date"})

    required = {"date", "open", "high", "low", "close", "volume"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV missing required columns: {sorted(missing)}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
    df = df.dropna(subset=["date"]).copy()

    if "adj_close" not in df.columns:
        df["adj_close"] = df["close"]

    numeric_cols = ["open", "high", "low", "close", "adj_close", "volume"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["open", "high", "low", "close", "volume"]).copy()
    df = df.sort_values("date").reset_index(drop=True)

    ordered_cols = ["date", "open", "high",
                    "low", "close", "adj_close", "volume"]
    other_cols = [c for c in df.columns if c not in ordered_cols]

    return df[ordered_cols + other_cols]


if __name__ == "__main__":
    # 測試下載功能
    df = load_price_data(
        ticker="0050.TW",
        start="2025-01-01",
        end="2025-12-31",
        refresh=False,
        use_cache=True,
        auto_adjust=False
    )
    print(df.head())
    print(df.columns)
    print(df.shape)
