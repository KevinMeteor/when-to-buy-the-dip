"""
Transform model scores into actionable recommendations. This includes:
- Generating recommendations based on shock scores and defined thresholds.
- Summarizing the distribution of recommendations across different drawdown states or thresholds.

"""


from __future__ import annotations

import pandas as pd
import numpy as np


def summarize_recommendations(
    recommendation_df: pd.DataFrame,
    group_cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Summarize recommendation frequencies.
    """
    if "recommendation" not in recommendation_df.columns:
        raise ValueError("recommendation_df must contain 'recommendation'.")

    if group_cols is None:
        group_cols = [
            "threshold"] if "threshold" in recommendation_df.columns else []

    work = recommendation_df.copy()

    if len(group_cols) == 0:
        out = (
            work.groupby("recommendation", dropna=False)
            .size()
            .reset_index(name="count")
        )
        out["pct"] = out["count"] / out["count"].sum()
        return out

    rows = []
    for keys, grp in work.groupby(group_cols, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)

        counts = grp["recommendation"].value_counts(dropna=False)
        total = counts.sum()

        for rec, cnt in counts.items():
            row = {col: key for col, key in zip(group_cols, keys)}
            row["recommendation"] = rec
            row["count"] = int(cnt)
            row["pct"] = float(cnt / total) if total > 0 else 0.0
            rows.append(row)

    return pd.DataFrame(rows)


def generate_recommendation(
    score_df: pd.DataFrame,
    buy_threshold: float = 60.0,
    scale_in_threshold: float = 40.0,
) -> pd.DataFrame:
    """
    Generate recommendation based on shock scores and thresholds.
        - If shock_score >= buy_threshold: "Buy"
        - If scale_in_threshold <= shock_score < buy_threshold: "Scale-In"
        - If shock_score < scale_in_threshold: "Wait"

    
    Returns a DataFrame with the same index as score_df and a new column "recommendation".
    """
    
    if "shock_score" not in score_df.columns:
        raise ValueError("score_df must contain 'shock_score'.")

    out = score_df.copy()

    out["recommendation"] = out["shock_score"].apply(
        lambda score: (
            "Buy" if score >= buy_threshold
            else "Scale-in" if score >= scale_in_threshold
            else "Wait"
        )
    )

    return out