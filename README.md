# ProcWatch

A small live process monitor for the Linux terminal, similar to `top`. It reads
directly from `/proc` and has no dependencies outside the Python standard library.

```
ProcWatch — Live Monitoring
===========================================================================
CPU:          5.74%
Memory:    2757.7 / 7242.7 MB (38.08%)
Load Avg:   0.16 0.16 0.20 (1m, 5m, 15m)
Processes: 295

PID     PPID    NAME                     STATE      CPU      MEMORY THREADS
---------------------------------------------------------------------------
4273    3886    gnome-shell              S        1.47%    230.4 MB      18
16056   15040   python3                  R        0.98%     15.1 MB       1
1       0       systemd                  S        0.00%     15.9 MB       1
```

## Requirements

- Linux
- Python 3.10 or newer

## Installation

```bash
git clone https://github.com/aleki21/ProcWatch.git
cd ProcWatch
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

## Usage

```bash
procwatch
```

Press `Ctrl+C` to stop.

| Option | Default | Description |
| --- | --- | --- |
| `--sort {cpu,memory}` | `cpu` | Sort processes by CPU or memory, highest first |
| `--limit N` | `20` | Number of processes to display |
| `--name TEXT` | none | Show only processes whose name contains `TEXT` (case-insensitive) |
| `--interval SECONDS` | `2.0` | Seconds between measurements |

`--limit` and `--interval` must be greater than 0. In a terminal, ProcWatch shows
fewer processes than `--limit` if the window is too short to fit them all.

For example, to show the 10 Python processes using the most memory, updated
every second:

```bash
procwatch --name python --sort memory --limit 10 --interval 1
```

## Reading the numbers

- **CPU** is averaged over the interval, as a share of the whole machine. On a
  4-core system, a process using one full core shows about 25%, where `top`
  shows 100% by default.
- **Memory** in the header is total memory minus available memory. In the table,
  it is each process's resident memory (`VmRSS`), which includes shared pages, so
  the rows can add up to more than the header figure.
- **PPID** is the ID of the parent process, the one that started it or adopted it.
- **STATE** is the kernel's one-letter code: `R` running, `S` sleeping, `D` waiting
  on I/O (can't be interrupted), `I` idle kernel thread, `T` stopped, `t` stopped by
  a debugger, `Z` zombie (finished, but not yet cleaned up by its parent).
- **Processes** is the number of processes after any `--name` filter, not only
  the rows shown.
- A new process appears once it has been measured at both ends of an interval.

## Development

Install the project in editable mode with pytest, then run the tests:

```bash
pip install -e . pytest
pytest
```

The code is in `src/procwatch`:

| Module | Purpose |
| --- | --- |
| `main.py` | Command-line options and entry point |
| `monitor.py` | The live monitoring loop |
| `cpu.py` | CPU snapshots and usage calculations |
| `system.py` | System memory and load average |
| `process.py` | Reading, sorting and filtering processes |
| `display.py` | The process table and terminal screen handling |
| `models.py` | The `Process` data class |

## License

MIT. See [LICENSE](LICENSE).
