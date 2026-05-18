class RegimeClassifier:
    @staticmethod
    def classify(
        volatility,
        imbalance,
        divergence,
    ):
        if volatility > 1:
            vol_regime = "HIGH_VOL"
        elif volatility > 0.3:
            vol_regime = "MEDIUM_VOL"
        else:
            vol_regime = "LOW_VOL"

        if abs(imbalance) > 0.4:
            liq_regime = "STRONG_IMBALANCE"
        elif abs(imbalance) > 0.15:
            liq_regime = "MEDIUM_IMBALANCE"
        else:
            liq_regime = "BALANCED"

        if abs(divergence) > 0.05:
            div_regime = "HIGH_FRAGMENTATION"
        elif abs(divergence) > 0.02:
            div_regime = "MEDIUM_FRAGMENTATION"
        else:
            div_regime = "LOW_FRAGMENTATION"

        return {
            "volatility_regime": vol_regime,
            "liquidity_regime": liq_regime,
            "divergence_regime": div_regime,
        }
