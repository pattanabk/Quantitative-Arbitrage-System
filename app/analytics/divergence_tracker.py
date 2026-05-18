from datetime import datetime


class DivergenceTracker:
    def __init__(self):
        self.active = {}

    def update(
        self,
        key,
        divergence_pct,
    ):
        now = datetime.utcnow()

        if key not in self.active:
            self.active[key] = {
                "first_seen": now,
                "last_seen": now,
                "max_divergence": abs(
                    divergence_pct
                ),
            }

        self.active[key][
            "last_seen"
        ] = now

        self.active[key][
            "max_divergence"
        ] = max(
            self.active[key][
                "max_divergence"
            ],
            abs(divergence_pct),
        )

        duration_ms = int(
            (
                now
                - self.active[key][
                    "first_seen"
                ]
            ).total_seconds()
            * 1000
        )

        return {
            "duration_ms":
                duration_ms,

            "max_divergence":
                self.active[key][
                    "max_divergence"
                ],
        }

    def cleanup(
        self,
        stale_seconds=30,
    ):
        now = datetime.utcnow()

        remove_keys = []

        for key, value in (
            self.active.items()
        ):
            age = (
                now
                - value["last_seen"]
            ).total_seconds()

            if age > stale_seconds:
                remove_keys.append(
                    key
                )

        for key in remove_keys:
            del self.active[key]
