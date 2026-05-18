from app.fees import EXCHANGE_FEES


class SpreadEngine:
    def __init__(self):
        self.books = {}

    def update(
        self,
        exchange,
        book,
    ):
        self.books[exchange] = book

    def simulate_fill(
        self,
        levels,
        size,
        side,
    ):
        remaining = size

        cost = 0
        filled = 0

        for price, qty in levels:
            if remaining <= 0:
                break

            take = min(
                remaining,
                qty,
            )

            cost += take * price

            filled += take

            remaining -= take

        if filled == 0:
            return None

        return cost / filled

    def detect(self):
        exchanges = list(
            self.books.keys()
        )

        opportunities = []

        if len(exchanges) < 2:
            return opportunities

        for buy_ex in exchanges:
            for sell_ex in exchanges:
                if buy_ex == sell_ex:
                    continue

                buy_book = self.books[
                    buy_ex
                ]

                sell_book = self.books[
                    sell_ex
                ]

                buy_fill = self.simulate_fill(
                    buy_book["asks"],
                    0.25,
                    "buy",
                )

        return opportunities
