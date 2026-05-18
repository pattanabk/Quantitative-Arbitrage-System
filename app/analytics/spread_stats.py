from statistics import mean


class SpreadStatistics:
    def __init__(self):
        self.net_spreads = []

    def update(
        self,
        spread_pct,
    ):
        self.net_spreads.append(
            spread_pct
        )

        if len(self.net_spreads) > 1000:
            self.net_spreads.pop(0)

    def snapshot(self):
        if not self.net_spreads:
            return {}

        spreads = self.net_spreads

        return {
            "count": len(spreads),
            "avg_net_spread":
                round(mean(spreads), 4),

            "max_net_spread":
                round(max(spreads), 4),

            "min_net_spread":
                round(min(spreads), 4),
        }
