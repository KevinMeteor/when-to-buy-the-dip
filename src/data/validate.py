"""
Chech data quality and integrity before analysis. This includes:
- Required columns
- Monotonic date index
- Missing values


"""

def validate_price_data(df):
    """
    Check required columns, monotonic index, missing values.
    """
    required_columns = {"Open", "High", "Low", "Close", "Adj Close", "Volume"}
    if not required_columns.issubset(df.columns):
        missing = required_columns - set(df.columns)
        raise ValueError(f"Missing required columns: {missing}")

    if not df.index.is_monotonic_increasing:
        raise ValueError("Date index must be sorted in increasing order.")

    if df.isnull().any().any():
        raise ValueError("Data contains missing values.")
