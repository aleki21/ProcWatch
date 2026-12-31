import os

import pytest

from procwatch import display
from procwatch.display import display_processes
from procwatch.models import Process


def test_display_processes(capsys):
    processes = [
        Process(
            pid=123,
            name="python",
            state="R",
            parent_pid=1,
            memory_kb=2048,
            threads=4,
            cpu_percent=15.5,
        )
    ]

    display_processes(processes)

    captured = capsys.readouterr()

    assert "PID" in captured.out
    assert "NAME" in captured.out
    assert "CPU" in captured.out
    assert "MEMORY" in captured.out
    assert "THREADS" in captured.out

    assert "123" in captured.out
    assert "python" in captured.out
    assert "15.50%" in captured.out
    assert "2.0 MB" in captured.out


def test_display_processes_respects_limit(capsys):
    processes = [
        Process(123, "python", "R", 1, 2048, 4, 15.5),
        Process(456, "chrome", "S", 1, 4096, 8, 10.0),
    ]

    display_processes(processes, limit=1)

    captured = capsys.readouterr()

    assert "python" in captured.out
    assert "chrome" not in captured.out
    


def test_full_screen_restores_terminal_after_interrupt(monkeypatch, capsys):
    monkeypatch.setattr(display.sys.stdout, "isatty", lambda: True)

    with pytest.raises(KeyboardInterrupt):
        with display.full_screen():
            display.clear_screen()
            raise KeyboardInterrupt

    output = capsys.readouterr().out

    assert output.startswith("\033[?1049h")
    assert output.endswith("\033[?1049l")
    assert "\033[3J" not in output


def test_no_control_sequences_when_not_a_terminal(monkeypatch, capsys):
    monkeypatch.setattr(display.sys.stdout, "isatty", lambda: False)

    with display.full_screen():
        display.clear_screen()

    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(
    ("lines", "expected"),
    [(50, 20), (30, 20), (29, 19), (24, 14), (5, 1), (0, 20)],
)
def test_fit_limit_uses_terminal_height(monkeypatch, lines, expected):
    monkeypatch.setattr(display.sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr(display.sys.stdout, "fileno", lambda: 1)
    monkeypatch.setattr(
        display.os,
        "get_terminal_size",
        lambda fd: os.terminal_size((80, lines)),
    )

    assert display.fit_limit(20) == expected


def test_fit_limit_unchanged_when_not_a_terminal(monkeypatch):
    monkeypatch.setattr(display.sys.stdout, "isatty", lambda: False)

    assert display.fit_limit(500) == 500


def test_display_processes_shows_state_and_parent_pid(capsys):
    process = Process(
        pid=123,
        name="python",
        state="S (sleeping)",
        parent_pid=45,
        memory_kb=2048,
        threads=4,
        cpu_percent=15.5,
    )

    display_processes([process])

    _, heading, divider, row = capsys.readouterr().out.splitlines()

    assert heading.split() == [
        "PID", "PPID", "NAME", "STATE", "CPU", "MEMORY", "THREADS",
    ]
    assert row.split() == [
        "123", "45", "python", "S", "15.50%", "2.0", "MB", "4",
    ]
    assert len(heading) == len(divider) == len(row)


def test_display_processes_shortens_long_names(capsys):
    process = Process(
        pid=1,
        name="kworker/u17:0-a-very-long-name",
        state="I (idle)",
        parent_pid=2,
        memory_kb=0,
        threads=1,
    )

    display_processes([process])

    _, heading, _, row = capsys.readouterr().out.splitlines()

    assert "kworker/u17:0-a-very-lon I " in row
    assert len(row) == len(heading)
