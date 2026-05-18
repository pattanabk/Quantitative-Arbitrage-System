import time


class DivergenceEpisodeTracker:
    def __init__(
        self,
        reset_threshold=0.005,
        stale_seconds=15,
    ):
        self.reset_threshold = (
            reset_threshold
        )

        self.stale_seconds = (
            stale_seconds
        )

        self.active = {}

    def update(
        self,
        key,
        divergence_pct,
    ):
        now = time.time()

        # =========================
        # reset if divergence tiny
        # =========================

        if (
            abs(divergence_pct)
            < self.reset_threshold
        ):
            if key in self.active:
                del self.active[key]

            return {
                "duration_ms": 0,
                "max_divergence":
                    divergence_pct,
                "episode_active": False,
            }

        # =========================
        # create new episode
        # =========================

        if key not in self.active:
            self.active[key] = {
                "start_time": now,
                "last_seen": now,
                "max_divergence":
                    abs(divergence_pct),
            }

        episode = self.active[key]

        episode["last_seen"] = now

        episode["max_divergence"] = max(
            episode["max_divergence"],
            abs(divergence_pct),
        )

        duration_ms = int(
            (
                now
                - episode["start_time"]
            ) * 1000
        )

        return {
            "duration_ms":
                duration_ms,

            "max_divergence":
                round(
                    episode[
                        "max_divergence"
                    ],
                    6,
                ),

            "episode_active":
                True,
        }

    def cleanup(self):
        now = time.time()

        stale_keys = []

        for key, value in (
            self.active.items()
        ):
            age = (
                now
                - value["last_seen"]
            )

            if age > self.stale_seconds:
                stale_keys.append(key)

        for key in stale_keys:
            del self.active[key]
