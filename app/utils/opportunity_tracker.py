from datetime import datetime


class OpportunityTracker:
    def __init__(self):
        self.active = {}

    def update(
        self,
        key,
        spread_pct,
    ):
        now = datetime.utcnow()

        if key not in self.active:
            self.active[key] = {
                "first_seen": now,
                "last_seen": now,
                "max_spread": spread_pct,
            }

        else:
            self.active[key][
                "last_seen"
            ] = now

            self.active[key][
                "max_spread"
            ] = max(
                self.active[key][
                    "max_spread"
                ],
                spread_pct,
            )

        duration_ms = int(
            (
                self.active[key][
                    "last_seen"
                ]
                - self.active[key][
                    "first_seen"
                ]
            ).total_seconds()
            * 1000
        )

        return {
            "duration_ms": duration_ms,
            "max_spread": self.active[
                key
            ]["max_spread"],
        }
