from contextlib import contextmanager
import os
import sys


# Line wrapping is off in full screen so that each row takes exactly one line.
ENTER_FULL_SCREEN = "\033[?1049h\033[?7l"
LEAVE_FULL_SCREEN = "\033[?7h\033[?1049l"
CLEAR_SCREEN = "\033[H\033[J"

# Lines used by everything except process rows: the system summary (6), the
# table heading (3) and the empty line the cursor ends on (1).
RESERVED_LINES = 10

TABLE_WIDTH = 75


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


def fit_limit(limit: int) -> int:
    """Reduce the process limit to the rows that fit in the terminal."""

    if not sys.stdout.isatty():
        return limit

    try:
        lines = os.get_terminal_size(sys.stdout.fileno()).lines
    except OSError:
        return limit

    if lines <= 0:
        # Some terminals do not report their size.
        return limit

    return min(limit, max(lines - RESERVED_LINES, 1))


def display_processes(processes, limit=20):
    """Display processes in a table."""

    print()

    print(
        f"{'PID':<8}"
        f"{'PPID':<8}"
        f"{'NAME':<25}"
        f"{'STATE':<6}"
        f"{'CPU':>8}"
        f"{'MEMORY':>12}"
        f"{'THREADS':>8}"
    )

    print("-" * TABLE_WIDTH)

    for process in processes[:limit]:
        memory_mb = process.memory_kb / 1024

        print(
            f"{process.pid:<8}"
            f"{process.parent_pid:<8}"
            f"{process.name[:24]:<25}"
            f"{process.state[:1]:<6}"
            f"{process.cpu_percent:>7.2f}%"
            f"{memory_mb:>9.1f} MB"
            f"{process.threads:>8}"
        )
