"""
Compare strategy results and summarize performance metrics. This includes:

"""

from __future__ import annotations

import numpy as np
import pandas as pd


def compare_strategies(*strategy_results: pd.DataFrame) -> pd.DataFrame:
    """
    Concatenate multiple strategy result tables.
    """
    valid = [df.copy()
             for df in strategy_results if df is not None and not df.empty]
    if len(valid) == 0:
        return pd.DataFrame()

    out = pd.concat(valid, ignore_index=True)
    return out


def summarize_strategy_results(
    results: pd.DataFrame,
    group_cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Summarize strategy performance.
    """
    if results.empty:
        return pd.DataFrame()

    required = ["strategy", "total_return",
                "annualized_return", "post_entry_max_drawdown"]
    missing = [c for c in required if c not in results.columns]
    if missing:
        raise ValueError(f"Missing required columns in results: {missing}")

    if group_cols is None:
        group_cols = ["strategy"]

    rows = []

    for keys, grp in results.groupby(group_cols, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)

        total = grp["total_return"].dropna()
        ann = grp["annualized_return"].dropna()
        mdd = grp["post_entry_max_drawdown"].dropna()

        row = {col: key for col, key in zip(group_cols, keys)}
        row.update(
            {
                "n_events": int(len(grp)),
                "mean_total_return": float(total.mean()) if len(total) else np.nan,
                "median_total_return": float(total.median()) if len(total) else np.nan,
                "win_rate": float((total > 0).mean()) if len(total) else np.nan,
                "mean_annualized_return": float(ann.mean()) if len(ann) else np.nan,
                "median_annualized_return": float(ann.median()) if len(ann) else np.nan,
                "mean_post_entry_max_drawdown": float(mdd.mean()) if len(mdd) else np.nan,
                "median_post_entry_max_drawdown": float(mdd.median()) if len(mdd) else np.nan,
                "p25_total_return": float(total.quantile(0.25)) if len(total) else np.nan,
                "p75_total_return": float(total.quantile(0.75)) if len(total) else np.nan,
            }
        )
        rows.append(row)

    out = pd.DataFrame(rows)

    sort_cols = [c for c in ["threshold", "strategy"] if c in out.columns]
    if sort_cols:
        out = out.sort_values(sort_cols).reset_index(drop=True)

    return out


def summarize_strategy_by_threshold(
    results: pd.DataFrame,
) -> pd.DataFrame:
    """
    Summarize results by threshold + strategy.
    """
    if "threshold" not in results.columns:
        raise ValueError(
            "results must contain 'threshold' for threshold-level summary.")

    return summarize_strategy_results(results, group_cols=["threshold", "strategy"])


if __name__ == "__main__":
    import matplotlib.pyplot as plt
    from pathlib import Path
    from typing import Optional
    from IPython.display import Markdown, display
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns

    from config.settings import DEFAULT_TICKER, DEFAULT_START, DEFAULT_END, DRAWDOWN_THRESHOLDS
    from src.data.load_data2 import load_price_data
    from src.data.preprocess import clean_price_data, add_returns
    from src.features.drawdown_features import compute_drawdown, compute_drawdown_duration, compute_rolling_drawdown
    from src.features.regime_features import add_moving_averages
    from src.shock.detect_events import detect_drawdown_events
    from src.strategy.all_in import simulate_all_in
    from src.strategy.dca import simulate_dca
    from src.strategy.wait_rule import simulate_wait_rule
    from src.strategy.compare_strategies import compare_strategies, summarize_strategy_results, summarize_strategy_by_threshold
    from src.visualization.strategy_plots import plot_strategy_performance, plot_strategy_distribution, plot_drawdown_after_entry, plot_strategy_by_threshold

    df = load_price_data(
        ticker=DEFAULT_TICKER,
        start=DEFAULT_START,
        end=DEFAULT_END,
        refresh=False,
        use_cache=True,
        auto_adjust=False,
    )

    df = clean_price_data(df)
    df = add_returns(df, price_col="close")

    df = compute_rolling_drawdown(
        df,
        window=252,
        min_periods=252,
        price_col="close",
        peak_col_name="rolling_peak",
        drawdown_col_name="drawdown",
    )

    df = compute_drawdown_duration(
        df,
        drawdown_col="drawdown",
        duration_col_name="drawdown_duration",
    )

    df = add_moving_averages(df, short_window=20, long_window=200)

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True).copy()

    events = detect_drawdown_events(
        df,
        thresholds=DRAWDOWN_THRESHOLDS,
        min_gap_days=20,
        drawdown_col="drawdown",
        peak_col="rolling_peak",
        price_col="close",
    )

    print("df shape:", df.shape)
    print("events shape:", events.shape)
    events.head()

    HOLDING_DAYS = 252
    DCA_DAYS = 63
    N_SLICES = 3
    WAIT_RULE_NAME = "MA20 stabilization"

    results_allin = simulate_all_in(df, events, holding_days=HOLDING_DAYS)
    results_dca = simulate_dca(
        df, events, holding_days=HOLDING_DAYS, dca_days=DCA_DAYS, n_slices=N_SLICES)
    results_wait = simulate_wait_rule(df, events, holding_days=HOLDING_DAYS)

    strategy_results = compare_strategies(
        results_allin, results_dca, results_wait)

    print("strategy_results shape:", strategy_results.shape)
    strategy_results.head()

    strategy_summary = summarize_strategy_results(strategy_results)
    strategy_summary
