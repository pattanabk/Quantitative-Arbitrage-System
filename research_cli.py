from rich import print

from app.research.lead_lag_research import (
    LeadLagResearch,
)

from app.research.predictive_signals import (
    PredictiveSignals,
)

from app.research.regime_analytics import (
    RegimeAnalytics,
)


leadlag = LeadLagResearch()

signals = PredictiveSignals()

regimes = RegimeAnalytics()

print({
    "average_persistence":
        leadlag.average_persistence(),

    "max_divergence":
        leadlag.max_divergence(),

    "venue_leaderboard":
        leadlag
        .venue_leaderboard()
        .to_dict("records"),

    "liq_div_corr":
        signals
        .liquidity_vs_divergence(),

    "volatility_regimes":
        regimes
        .volatility_regimes(),

    "imbalance_regimes":
        regimes
        .imbalance_regimes(),
})
