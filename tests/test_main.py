import signal
import sys
import pytest

from procwatch import main


def test_parse_arguments_defaults(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["procwatch"])

    args = main.parse_arguments()

    assert args.sort == "cpu"
    assert args.limit == 20
    assert args.name is None
    assert args.interval == 2.0


def test_parse_arguments_custom_values(monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "procwatch",
            "--sort", "memory",
            "--limit", "10",
            "--name", "chrome",
            "--interval", "1.5",
        ],
    )

    args = main.parse_arguments()

    assert args.sort == "memory"
    assert args.limit == 10
    assert args.name == "chrome"
    assert args.interval == 1.5


def test_parse_arguments_invalid_sort(monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["procwatch", "--sort", "invalid"],
    )

    with pytest.raises(SystemExit):
        main.parse_arguments()


@pytest.mark.parametrize("value", ["0", "-1", "1.5", "abc", ""])
def test_parse_arguments_invalid_limit(monkeypatch, capsys, value):
    monkeypatch.setattr(sys, "argv", ["procwatch", "--limit", value])

    with pytest.raises(SystemExit) as error:
        main.parse_arguments()

    assert error.value.code == 2
    assert (
        f"argument --limit: {value!r} is not a whole number greater than 0"
        in capsys.readouterr().err
    )


@pytest.mark.parametrize(
    "value",
    ["0", "-1", "-0.5", "nan", "inf", "abc", ""],
)
def test_parse_arguments_invalid_interval(monkeypatch, capsys, value):
    monkeypatch.setattr(sys, "argv", ["procwatch", "--interval", value])

    with pytest.raises(SystemExit) as error:
        main.parse_arguments()

    assert error.value.code == 2
    assert (
        f"argument --interval: {value!r} "
        "is not a number of seconds greater than 0"
        in capsys.readouterr().err
    )


def test_parse_arguments_accepts_small_values(monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["procwatch", "--limit", "1", "--interval", "0.1"],
    )

    args = main.parse_arguments()

    assert args.limit == 1
    assert args.interval == 0.1


def test_main_calls_run_monitor(monkeypatch):
    captured = {}

    def mock_run_monitor(**kwargs):
        captured.update(kwargs)

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "procwatch",
            "--sort", "memory",
            "--limit", "10",
            "--name", "chrome",
            "--interval", "1.5",
        ],
    )

    monkeypatch.setattr(main, "run_monitor", mock_run_monitor)

    main.main()

    assert captured == {
        "interval": 1.5,
        "sort_by": "memory",
        "limit": 10,
        "name": "chrome",
    }


def test_main_handles_keyboard_interrupt(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["procwatch"])

    def mock_run_monitor(**kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(main, "run_monitor", mock_run_monitor)

    main.main()

    captured = capsys.readouterr()

    assert "ProcWatch stopped." in captured.out


def test_handle_termination_exits_with_signal_status():
    with pytest.raises(SystemExit) as error:
        main.handle_termination(signal.SIGTERM, None)

    assert error.value.code == 143
