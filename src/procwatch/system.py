from pathlib import Path


PROC_PATH = Path("/proc")


def get_memory_info() -> dict[str, int]:
    """Return memory information from /proc/meminfo in kB."""

    meminfo_file = PROC_PATH / "meminfo"

    memory = {}

    with meminfo_file.open() as file:
        for line in file:
            key, value = line.split(":", 1)

            parts = value.strip().split()

            if not parts:
                continue

            memory[key] = int(parts[0])

    return memory


def get_memory_usage() -> tuple[int, int, float]:
    """Return used memory, total memory and usage percentage."""

    memory = get_memory_info()

    total = memory["MemTotal"]
    available = memory["MemAvailable"]

    used = total - available

    percentage = (used / total) * 100

    return used, total, percentage