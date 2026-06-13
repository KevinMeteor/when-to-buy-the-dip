"""
Simple rule-based regime
classification features for financial time series data.
- Moving average crossover for trend regime
- Realized volatility for vol regime

"""


from __future__ import annotations

import numpy as np
import pandas as pd


def add_moving_averages(
    df: pd.DataFrame,
    short_window: int = 20,
    long_window: int = 200,
    price_col: str = "close",
) -> pd.DataFrame:
    """
    Add moving average columns.

    Parameters
    ----------
    df : pd.DataFrame
        Input price DataFrame.
    short_window : int
        Short moving average window, default 20.
    long_window : int
        Long moving average window, default 200.
    price_col : str
        Price column used to compute moving averages.

    Returns
    -------
    pd.DataFrame
        Original df plus:
        - ma{short_window}
        - ma{long_window}

    Notes
    -----
    Uses min_periods=1 so the early rows are still populated.
    """
    if price_col not in df.columns:
        raise ValueError(f"'{price_col}' not found in DataFrame.")

    if short_window <= 0 or long_window <= 0:
        raise ValueError(
            "short_window and long_window must be positive integers.")

    out = df.copy()

    out[f"ma{short_window}"] = (
        out[price_col]
        .rolling(window=short_window, min_periods=1)
        .mean()
    )

    out[f"ma{long_window}"] = (
        out[price_col]
        .rolling(window=long_window, min_periods=1)
        .mean()
    )

    return out


def classify_trend_regime(
    df: pd.DataFrame,
    price_col: str = "close",
    long_ma_col: str = "ma200",
) -> pd.DataFrame:
    """
    Classify simple trend regime based on long moving average.

    Rule
    ----
    - bull: close >= ma200
    - bear: close < ma200

    Returns
    -------
    pd.DataFrame
        Original df plus:
        - trend_regime
        - above_ma200 (1/0)
    """
    required = [price_col, long_ma_col]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    out = df.copy()

    out["above_ma200"] = (out[price_col] >= out[long_ma_col]).astype(int)
    out["trend_regime"] = np.where(
        out[price_col] >= out[long_ma_col],
        "bull",
        "bear",
    )

    return out


def add_realized_volatility(
    df: pd.DataFrame,
    window: int = 20,
    return_col: str = "log_ret",
    annualize: bool = True,
    trading_days_per_year: int = 252,
) -> pd.DataFrame:
    """
    Add rolling realized volatility from return series.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame
    window : int
        Rolling window length
    return_col : str
        Return column, usually log_ret
    annualize : bool
        Whether to annualize volatility
    trading_days_per_year : int
        Used when annualize=True

    Returns
    -------
    pd.DataFrame
        Original df plus:
        - realized_vol
    """
    if return_col not in df.columns:
        raise ValueError(f"'{return_col}' not found in DataFrame.")
    if window <= 0:
        raise ValueError("window must be positive.")

    out = df.copy()

    vol = out[return_col].rolling(
        window=window, min_periods=max(2, window // 2)).std()

    if annualize:
        vol = vol * np.sqrt(trading_days_per_year)

    out["realized_vol"] = vol
    return out


def classify_vol_regime(
    df: pd.DataFrame,
    vol_col: str = "realized_vol",
    method: str = "median",
    threshold: float | None = None,
) -> pd.DataFrame:
    """
    Classify volatility regime.

    Methods
    -------
    - median: high_vol if vol > sample median
    - threshold: high_vol if vol > threshold

    Returns
    -------
    pd.DataFrame
        Original df plus:
        - vol_regime
        - high_vol_flag
    """
    if vol_col not in df.columns:
        raise ValueError(f"'{vol_col}' not found in DataFrame.")

    out = df.copy()

    vol = pd.to_numeric(out[vol_col], errors="coerce")

    if method == "median":
        cutoff = float(vol.median(skipna=True))
    elif method == "threshold":
        if threshold is None:
            raise ValueError(
                "threshold must be provided when method='threshold'.")
        cutoff = float(threshold)
    else:
        raise ValueError("method must be either 'median' or 'threshold'.")

    out["high_vol_flag"] = (vol > cutoff).astype("Int64")
    out["vol_regime"] = np.where(vol > cutoff, "high_vol", "low_vol")

    # keep NaN rows clean if vol itself missing
    missing_mask = vol.isna()
    out.loc[missing_mask, "high_vol_flag"] = pd.NA
    out.loc[missing_mask, "vol_regime"] = pd.NA

    return out


def add_regime_features(
    df: pd.DataFrame,
    price_col: str = "close",
    return_col: str = "log_ret",
    short_window: int = 20,
    long_window: int = 200,
    vol_window: int = 20,
) -> pd.DataFrame:
    """
    Convenience wrapper to generate the most common regime-related features.

    Output columns
    --------------
    - ma20 / ma200 (or specified windows)
    - above_ma200
    - trend_regime
    - realized_vol
    - high_vol_flag
    - vol_regime
    """
    out = df.copy()

    out = add_moving_averages(
        out,
        short_window=short_window,
        long_window=long_window,
        price_col=price_col,
    )

    out = classify_trend_regime(
        out,
        price_col=price_col,
        long_ma_col=f"ma{long_window}",
    )

    out = add_realized_volatility(
        out,
        window=vol_window,
        return_col=return_col,
        annualize=True,
    )

    out = classify_vol_regime(
        out,
        vol_col="realized_vol",
        method="median",
    )

    return out
