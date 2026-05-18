
def funding_signal(funding_a, funding_b):
    diff = funding_a - funding_b

    if diff > 0.0005:
        return "SHORT_A_LONG_B"

    return "NO_SIGNAL"
