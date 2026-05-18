from rich import print


class OpportunityNotifier:
    @staticmethod
    def alert(data: dict):
        print(
            "[green]"
            "PROFITABLE OPPORTUNITY"
            "[/green]"
        )

        print(data)
