class EventFilter:
    @staticmethod
    def significant_divergence(
        divergence_pct,
        duration_ms,
    ):
        return (
            abs(divergence_pct) > 0.03
            and duration_ms > 5000
        )

    @staticmethod
    def high_volatility(
        volatility,
    ):
        return volatility > 0.5

    @staticmethod
    def strong_imbalance(
        imbalance,
    ):
        return abs(imbalance) > 0.3
