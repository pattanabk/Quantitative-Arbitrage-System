class DivergenceAnalyzer:
    @staticmethod
    def compare(state):
        snapshot = dict(state)

        keys = list(
            snapshot.keys()
        )

        results = []

        for i in range(
            len(keys)
        ):
            for j in range(
                i + 1,
                len(keys),
            ):
                ex1, sym1 = keys[i]

                ex2, sym2 = keys[j]

                # only compare same asset
                if sym1 != sym2:
                    continue

                data1 = snapshot[
                    keys[i]
                ]

                data2 = snapshot[
                    keys[j]
                ]

                mid1 = data1[
                    "mid_price"
                ]

                mid2 = data2[
                    "mid_price"
                ]

                bid_div = round(
                    data1["bid"]
                    - data2["bid"],
                    4,
                )

                ask_div = round(
                    data1["ask"]
                    - data2["ask"],
                    4,
                )

                divergence = round(
                    mid1 - mid2,
                    4,
                )

                divergence_pct = round(
                    divergence
                    / mid2
                    * 100,
                    6,
                )

                results.append({
                    "symbol": sym1,

                    "exchange_a":
                        ex1,

                    "exchange_b":
                        ex2,

                    "mid_a":
                        mid1,

                    "mid_b":
                        mid2,

                    "bid_divergence":
                        bid_div,

                    "ask_divergence":
                        ask_div,

                    "divergence":
                        divergence,

                    "divergence_pct":
                        divergence_pct,
                })

        return results
