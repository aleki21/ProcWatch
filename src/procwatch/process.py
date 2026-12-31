from pathlib import Path

from procwatch.models import Process
from procwatch.cpu import measure_cpu_usage


PROC_PATH = Path("/proc")


def get_process_status(pid: int) -> dict:
    """Read basic information about a Linux process."""

    status_file = PROC_PATH / str(pid) / "status"

    process_info = {}

    try:
        with status_file.open() as file:
            for line in file:
                key, value = line.split(":", 1)
                process_info[key] = value.strip()
    except FileNotFoundError as error:
        raise ProcessLookupError(f"Process {pid} does not exist") from error

    return process_info


def get_process_ids() -> list[int]:
    """Return the PIDs of all currently running processes."""

    process_ids = []

    for entry in PROC_PATH.iterdir():
        if entry.name.isdigit():
            process_ids.append(int(entry.name))

    return sorted(process_ids)


def get_process(pid: int) -> Process:
    """Return structured information about a process."""

    status = get_process_status(pid)

    return Process(
        pid=int(status["Pid"]),
        name=status["Name"],
        state=status["State"],
        parent_pid=int(status["PPid"]),
        memory_kb=int(status.get("VmRSS", "0 kB").split()[0]),
        threads=int(status.get("Threads", "1")),
    )


def get_processes() -> list[Process]:
    """Return information about all currently running processes."""

    processes = []

    for pid in get_process_ids():
        try:
            process = get_process(pid)
            processes.append(process)

        except (ProcessLookupError, FileNotFoundError):
            # The process may have exited during inspection.
            continue

    return processes


def get_processes_with_cpu_usage(interval: float = 1.0) -> list[Process]:
    """Return processes with CPU usage measured over an interval."""

    system_cpu, cpu_usage = measure_cpu_usage(interval)

    processes = []

    for pid, cpu_percent in cpu_usage.items():
        try:
            process = get_process(pid)
            process.cpu_percent = cpu_percent
            processes.append(process)

        except (ProcessLookupError, FileNotFoundError, KeyError):
            # The process may have exited during inspection.
            continue

    return processes


def sort_by_cpu(processes: list[Process]) -> list[Process]:
    """Return processes sorted by CPU usage."""

    return sorted(
        processes,
        key=lambda process: process.cpu_percent,
        reverse=True,
    )


def sort_by_memory(processes: list[Process]) -> list[Process]:
    """Return processes sorted by memory usage."""

    return sorted(
        processes,
        key=lambda process: process.memory_kb,
        reverse=True,
    )


def filter_by_name(processes: list[Process], name: str) -> list[Process]:
    """Return processes whose name contains the given text."""

    name = name.lower()

    return [
        process
        for process in processes
        if name in process.name.lower()
    ]
