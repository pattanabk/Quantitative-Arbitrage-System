
def divergence_signal(zscore, threshold=2.0):
    if zscore > threshold:
        return "SHORT_PREMIUM_EXCHANGE"

    if zscore < -threshold:
        return "LONG_DISCOUNT_EXCHANGE"

    return "NEUTRAL"
