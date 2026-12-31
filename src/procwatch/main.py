import argparse
import math
import signal
import sys

from procwatch.monitor import run_monitor


def positive_int(value: str) -> int:
    """Parse a whole number greater than zero."""

    try:
        number = int(value)
    except ValueError:
        number = 0

    if number <= 0:
        raise argparse.ArgumentTypeError(
            f"{value!r} is not a whole number greater than 0"
        )

    return number


def positive_seconds(value: str) -> float:
    """Parse a finite number of seconds greater than zero."""

    try:
        number = float(value)
    except ValueError:
        number = 0.0

    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError(
            f"{value!r} is not a number of seconds greater than 0"
        )

    return number


def parse_arguments():
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(
        description="ProcWatch - Linux process monitoring tool"
    )

    parser.add_argument(
        "--sort",
        choices=["cpu", "memory"],
        default="cpu",
        help="Sort processes by CPU or memory",
    )

    parser.add_argument(
        "--limit",
        type=positive_int,
        default=20,
        help="Number of processes to display",
    )

    parser.add_argument(
        "--name",
        type=str,
        help="Filter processes by name",
    )

    parser.add_argument(
        "--interval",
        type=positive_seconds,
        default=2.0,
        help="Seconds between measurements",
    )

    return parser.parse_args()


def handle_termination(signum, frame):
    """Exit normally on a termination signal so the terminal is restored."""

    sys.exit(128 + signum)


def main():
    args = parse_arguments()

    signal.signal(signal.SIGTERM, handle_termination)

    try:
        run_monitor(
            interval=args.interval,
            sort_by=args.sort,
            limit=args.limit,
            name=args.name,
        )
    except KeyboardInterrupt:
        print("\nProcWatch stopped.")


if __name__ == "__main__":
    main()
