"""
Bucket analysis functions

"""

import pandas as pd


def analyze_by_bucket(
    event_df: pd.DataFrame,
    bucket_col: str,
    target_col: str
) -> pd.DataFrame:
    """
    Summarize target by bucket.
    """
