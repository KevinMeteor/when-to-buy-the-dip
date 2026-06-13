"""
Logistic regression model to predict recovery after drawdown events.

"""


import pandas as pd

def build_recovery_model_dataset(
    events_with_features: pd.DataFrame,
    recovery_df: pd.DataFrame,
    target_horizon: int = 252
) -> pd.DataFrame:
    """
    Build modeling dataset with y = recovered within horizon.
    """

def fit_logistic_recovery_model(model_df, feature_cols, target_col):
    """
    Fit logistic regression model.
    Return fitted model and metrics.
    """