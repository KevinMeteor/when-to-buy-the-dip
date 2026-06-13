"""
Label events in the data based on drawdown thresholds. This includes:
- Labeling each day with the most severe drawdown threshold breached
- Avoiding event clustering by enforcing a minimum gap between events
"""

import pandas as pd


def label_drawdown_bucket(events: pd.DataFrame) -> pd.DataFrame:
    """
    Convert threshold or drawdown into bucket labels.
    """


def attach_event_features(
    df: pd.DataFrame,
    events: pd.DataFrame,
    feature_cols: list[str]
) -> pd.DataFrame:
    """
    Merge selected market features into event table.
    """
