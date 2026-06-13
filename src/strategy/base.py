"""
Define the StrategyResult dataclass to store results of trading strategy backtests. This includes:
- event_date: The date of the shock event
- strategy_name: Name of the strategy being evaluated
- entry_date: Date when the strategy would enter the position
- exit_date: Date when the strategy would exit the position
- holding_days: Number of days the position was held
- total_return: Total return over the holding period
- annualized_return: Annualized return based on total return and holding days
- max_drawdown: Maximum drawdown experienced during the holding period


"""


from dataclasses import dataclass


@dataclass
class StrategyResult:
    event_date: str
    strategy_name: str
    entry_date: str
    exit_date: str
    holding_days: int
    total_return: float
    annualized_return: float
    max_drawdown: float
