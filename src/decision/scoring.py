"""
Rule-based scoring functions to identify shock opportunities in financial data.

"""



from __future__ import annotations

import numpy as np
import pandas as pd


def build_decision_feature_table(
    df: pd.DataFrame,
    events: pd.DataFrame,
    feature_cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Attach selected market features from df to each event row.

    Parameters
    ----------
    df : pd.DataFrame
        Full daily dataset with feature columns already computed
    events : pd.DataFrame
        Event table with event_index / event_date
    feature_cols : list[str] | None
        Features to copy from df to events

    Returns
    -------
    pd.DataFrame
        Event-level feature table
    """
    required_df = ["date"]
    missing_df = [c for c in required_df if c not in df.columns]
    if missing_df:
        raise ValueError(f"Missing required columns in df: {missing_df}")

    required_ev = ["event_date", "event_index"]
    missing_ev = [c for c in required_ev if c not in events.columns]
    if missing_ev:
        raise ValueError(f"Missing required columns in events: {missing_ev}")

    work = df.copy().reset_index(drop=True)
    evs = events.copy().reset_index(drop=True)

    if feature_cols is None:
        candidate_cols = [
            "drawdown",
            "underwater_days", # mean "drawdown_duration"
            "ma20",
            "ma200",
            "trend_regime",
            "realized_vol",
            "vol_regime",
            "mom_5d",
            "mom_20d",
            "ma20_gap",
            "ma200_gap",
            "ret",
            "log_ret",
            "close",
        ]
        feature_cols = [c for c in candidate_cols if c in work.columns]

    rows = []
    for _, ev in evs.iterrows():
        idx = int(ev["event_index"])
        if idx < 0 or idx >= len(work):
            continue

        row = dict(ev)

        for col in feature_cols:
            row[col] = work.loc[idx, col]

        rows.append(row)

    return pd.DataFrame(rows)


def _score_drawdown_severity(x: pd.DataFrame) -> float:
    """
    Severity-first drawdown score.
    
    Parameters
    ----------
    x : pd.DataFrame 
        The column containing drawdown value, e.g. -0.08 for -8%
    
    Returns
    -------
    float
        Score from 0.0 to 60.0 based on drawdown severity.

    A deeper rolling drawdown receives a higher score.
    The score is capped at 60.0 points when drawdown reaches -20% or worse.
    """
    if pd.isna(x):
        return 0.0

    dd = abs(min(float(x), 0.0)) # Convert negative drawdown to positive severity
    
    return float(np.clip(dd / 0.20 * 60.0, 0.0, 60.0)) # scale to 0~60 based on severity, cap at -20% or worse


def _score_stabilization(row: pd.Series) -> float:
    """
    Add points when the market shows some stabilization signs.
    
    Parameters
    ----------
    row : pd.Series
        A row of the feature DataFrame, expected to contain:
        - mom_20d: 20-day momentum
        - ma20_gap: gap between price and MA20
        - trend_regime: current trend regime (e.g. 'bull', 'bear', 'neutral')
    
    Returns
    -------
    float
        The stabilization score from 0.0 to 25.0.
        
    Positive or less negative momentum, smaller MA gap, or supportive trend add points.
    
    """
    score = 0.0

    if "mom_20d" in row and pd.notna(row["mom_20d"]):
        if row["mom_20d"] > 0:
            score += 10
        elif row["mom_20d"] > -0.03:
            score += 5

    if "ma20_gap" in row and pd.notna(row["ma20_gap"]):
        if row["ma20_gap"] > -0.02:
            score += 8
        elif row["ma20_gap"] > -0.06:
            score += 4

    if "trend_regime" in row and pd.notna(row["trend_regime"]):
        if row["trend_regime"] in ["uptrend", "bull", "positive"]:
            score += 7
        elif row["trend_regime"] in ["neutral", "sideways"]:
            score += 3

    return float(np.clip(score, 0.0, 25.0))


def _score_risk_penalty(row: pd.Series) -> float:
    """
    Penalize situations where downside risk may still be elevated.
    
    Parameters
    ----------
    row : pd.Series
        A row of the feature DataFrame, expected to contain:
        - vol_regime: current volatility regime (e.g. 'low', 'medium', 'high')
        - mom_20d: 20-day momentum
        - ma20_gap: gap between price and MA20
    
    Returns
    -------
    float       
        The risk penalty score from 0.0 to 20.0.

    High volatility, sharp negative momentum, or extreme MA gap reduce the score.
        The penalty is capped at 20.0 points for extreme cases.
        
    """
    penalty = 0.0

    if "vol_regime" in row and pd.notna(row["vol_regime"]):
        if row["vol_regime"] in ["high", "extreme", "crisis"]:
            penalty += 10
        elif row["vol_regime"] in ["medium", "elevated"]:
            penalty += 5

    if "mom_20d" in row and pd.notna(row["mom_20d"]):
        if row["mom_20d"] < -0.08:
            penalty += 8
        elif row["mom_20d"] < -0.04:
            penalty += 4

    if "ma20_gap" in row and pd.notna(row["ma20_gap"]):
        if row["ma20_gap"] < -0.10:
            penalty += 5

    return float(np.clip(penalty, 0.0, 20.0))


def compute_shock_score(
    feature_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Compute a 0~100 shock score using a severity-first framework.

    Design philosophy
    -----------------
    The score is designed to match the decision logic:

    - BUY:
      The market has already fallen significantly, and some stabilization signs exist.

    - SCALE IN:
      The market has declined, but the bottom is still uncertain.

    - WAIT:
      The market signal is unclear or downside risk may still be elevated.
    
    Score meaning
    ----------------
    - High score → stronger entry condition
    
    - Medium score → scale-in / DCA
    
    - Low score → wait

    Score components
    ----------------
    1. Drawdown severity score, 0~60
       Deeper rolling drawdowns receive higher scores.

    2. Stabilization score, 0~25
       Positive or less negative momentum, smaller MA gap, or supportive trend add points.

    3. Risk penalty, 0~20
       High volatility, sharp negative momentum, or extreme MA gap reduce the score.
       
    score = drawdown_severity + stabilization - risk_penalty, capped at 100 and floored at 0.
    
    The framework intentionally assigns the largest weight to drawdown severity because the project focuses on buy-the-dip opportunities. 
    Stabilization signals are used as confirmation,  while risk penalties prevent the score from blindly favoring severe but unstable selloffs.
    """
    required = ["event_date", "drawdown"]
    missing = [c for c in required if c not in feature_df.columns]
    if missing:
        raise ValueError(f"Missing required columns in feature_df: {missing}")

    out = feature_df.copy()

    out["score_drawdown_severity"] = out["drawdown"].apply(
        _score_drawdown_severity
    )

    out["score_stabilization"] = out.apply(
        _score_stabilization,
        axis=1,
    )

    out["score_risk_penalty"] = out.apply(
        _score_risk_penalty,
        axis=1,
    )

    out["raw_score"] = (
        out["score_drawdown_severity"]
        + out["score_stabilization"]
        - out["score_risk_penalty"]
    )

    out["shock_score"] = out["raw_score"].clip(lower=0, upper=100)

    return out


def summarize_decision_scores(
    score_df: pd.DataFrame,
    group_cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Summarize decision scores.
    """
    if "shock_score" not in score_df.columns:
        raise ValueError("score_df must contain 'shock_score'.")

    if group_cols is None:
        group_cols = ["threshold"] if "threshold" in score_df.columns else []

    if len(group_cols) == 0:
        return pd.DataFrame(
            {
                "n_events": [len(score_df)],
                "mean_shock_score": [float(score_df["shock_score"].mean())],
                "median_shock_score": [float(score_df["shock_score"].median())],
                "min_shock_score": [float(score_df["shock_score"].min())],
                "max_shock_score": [float(score_df["shock_score"].max())],
            }
        )

    rows = []
    for keys, grp in score_df.groupby(group_cols, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)

        row = {col: key for col, key in zip(group_cols, keys)}
        row.update(
            {
                "n_events": int(len(grp)),
                "mean_shock_score": float(grp["shock_score"].mean()),
                "median_shock_score": float(grp["shock_score"].median()),
                "min_shock_score": float(grp["shock_score"].min()),
                "max_shock_score": float(grp["shock_score"].max()),
            }
        )
        rows.append(row)

    return pd.DataFrame(rows)
