import time

from procwatch.display import display_processes
from procwatch.process import (
    filter_by_name,
    get_processes_with_cpu_usage,
    sort_by_cpu,
    sort_by_memory,
)


def run_monitor(
    interval: float = 2.0,
    sort_by: str = "cpu",
    limit: int = 20,
    name: str | None = None,
):
    """Continuously monitor and display processes."""

    while True:
        processes = get_processes_with_cpu_usage(interval)

        if name:
            processes = filter_by_name(processes, name)

        if sort_by == "cpu":
            processes = sort_by_cpu(processes)
        else:
            processes = sort_by_memory(processes)

        # Clear the terminal.
        print("\033[2J\033[H", end="")

        print("ProcWatch — Live Monitoring")
        print(f"Refreshing every {interval:g} seconds")
        print(f"Processes detected: {len(processes)}")

        display_processes(
            processes,
            limit=limit,
        )