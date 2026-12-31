from contextlib import contextmanager
import sys


ENTER_FULL_SCREEN = "\033[?1049h"
LEAVE_FULL_SCREEN = "\033[?1049l"
CLEAR_SCREEN = "\033[H\033[J"


def write_control(sequence: str):
    """Send a control sequence, but only when writing to a terminal."""

    if sys.stdout.isatty():
        sys.stdout.write(sequence)
        sys.stdout.flush()


def clear_screen():
    """Clear the visible screen without touching the scrollback."""

    write_control(CLEAR_SCREEN)


@contextmanager
def full_screen():
    """Use the terminal's alternate screen, restoring the original after."""

    write_control(ENTER_FULL_SCREEN + CLEAR_SCREEN)

    try:
        yield
    finally:
        write_control(LEAVE_FULL_SCREEN)


def display_processes(processes, limit=20):
    """Display processes in a table."""

    print()

    print(
        f"{'PID':<8}"
        f"{'NAME':<25}"
        f"{'CPU':>8}"
        f"{'MEMORY':>12}"
        f"{'THREADS':>8}"
    )

    print("-" * 66)

    for process in processes[:limit]:
        memory_mb = process.memory_kb / 1024

        print(
            f"{process.pid:<8}"
            f"{process.name:<25}"
            f"{process.cpu_percent:>7.2f}%"
            f"{memory_mb:>9.1f} MB"
            f"{process.threads:>8}"
        )
