from rich.console import Console
from rich.table import Table


class TerminalDashboard:
    @staticmethod
    def render(snapshot):
        console = Console()

        table = Table(
            title="Spread Analytics"
        )

        table.add_column(
            "Metric"
        )

        table.add_column(
            "Value"
        )

        for key, value in snapshot.items():
            table.add_row(
                str(key),
                str(value),
            )

        console.print(table)
