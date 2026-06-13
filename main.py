from config.settings import DEFAULT_TICKER, DEFAULT_START, DEFAULT_END
from src.data.load_data import load_price_data
from src.data.preprocess import clean_price_data, add_returns
from src.features.drawdown_features import compute_drawdown
from src.features.regime_features import add_moving_averages, classify_trend_regime, add_realized_volatility, classify_vol_regime
from src.features.market_features import add_momentum_features, add_distance_to_ma
from src.shock.detect_events import detect_drawdown_events
from src.shock.event_windows import compute_forward_returns
from src.analysis.event_study import summarize_event_returns
from src.recovery.time_to_recovery import compute_recovery_time
from src.recovery.recovery_metrics import recovery_statistics
from src.strategy.all_in import simulate_all_in
from src.strategy.dca import simulate_dca
from src.strategy.wait_rule import simulate_wait_rule
from src.strategy.compare_strategies import summarize_strategy_results
from src.shock.labeling import attach_event_features
from src.decision.scoring import compute_shock_score
from src.decision.recommendation import generate_recommendation


def run_pipeline():
    df = load_price_data(DEFAULT_TICKER, DEFAULT_START, DEFAULT_END)
    df = clean_price_data(df)
    df = add_returns(df)
    df = compute_drawdown(df)
    df = add_moving_averages(df)
    df = classify_trend_regime(df)
    df = add_realized_volatility(df)
    df = classify_vol_regime(df)
    df = add_momentum_features(df)
    df = add_distance_to_ma(df)

    events = detect_drawdown_events(
        df, thresholds=[-0.05, -0.10, -0.15, -0.20])

    fwd_returns = compute_forward_returns(
        df, events, horizons=[5, 20, 60, 120, 252])
    event_summary = summarize_event_returns(fwd_returns)

    recovery_df = compute_recovery_time(df, events)
    recovery_stats = recovery_statistics(recovery_df)

    all_in_res = simulate_all_in(df, events)
    dca_res = simulate_dca(df, events)
    wait_res = simulate_wait_rule(df, events)

    strategy_results = pd.concat(
        [all_in_res, dca_res, wait_res], ignore_index=True)
    strategy_summary = summarize_strategy_results(strategy_results)

    events_feat = attach_event_features(
        df,
        events,
        feature_cols=["drawdown", "trend_regime",
                      "vol_regime", "mom_20d", "ma20_gap"]
    )
    score_df = compute_shock_score(events_feat)
    decision_df = generate_recommendation(score_df)

    return {
        "df": df,
        "events": events,
        "fwd_returns": fwd_returns,
        "event_summary": event_summary,
        "recovery_df": recovery_df,
        "recovery_stats": recovery_stats,
        "strategy_results": strategy_results,
        "strategy_summary": strategy_summary,
        "decision_df": decision_df,
    }


if __name__ == "__main__":
    outputs = run_pipeline()
