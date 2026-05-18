class MarketState:
    def __init__(self):
        self.books = {}

    def update(
        self,
        exchange,
        symbol,
        data,
    ):
        key = (
            exchange,
            symbol,
        )

        self.books[key] = data

    def snapshot(self):
        return self.books
