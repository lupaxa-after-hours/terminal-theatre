"""CLI behaviour for the simulated performance."""

from __future__ import annotations

import pytest

from lupaxa.terminal_theatre.cli import main
from lupaxa.terminal_theatre.repertoire import STYLES
from lupaxa.terminal_theatre.version import get_version


def _silence(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("lupaxa.terminal_theatre.performance.time.sleep", lambda _seconds: None)


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    """The version line reports the package version."""
    assert main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == f"terminal-theatre {get_version()}"


def test_help_states_that_nothing_happens(capsys: pytest.CaptureFixture[str]) -> None:
    """Running with no command explains that the tool only performs."""
    assert main([]) == 2
    error = capsys.readouterr().err
    assert "Nothing is compiled" in error
    assert "filesystem changes" in error


def test_default_compile_matches_the_sample(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """The default compile style is the CMake-shaped sample."""
    _silence(monkeypatch)
    assert main(["compile", "--seed", "1", "--no-colour"]) == 0
    output = capsys.readouterr().out
    assert "[  4%] Resolving build dependencies" in output
    assert "src/lumen/allocator.c" in output
    assert "warning: deprecated compatibility layer enabled" in output
    assert "[100%] Build completed successfully" in output
    assert "✓ Build finished in " in output


def test_seed_is_reproducible(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """The same seed and arguments print the same performance."""
    _silence(monkeypatch)
    assert main(["test", "--style", "pytest", "--seed", "7", "--no-colour"]) == 0
    first = capsys.readouterr().out
    assert main(["test", "--style", "pytest", "--seed", "7", "--no-colour"]) == 0
    assert capsys.readouterr().out == first


def test_project_name_is_slugified(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """A project name is copied into the fictional paths."""
    _silence(monkeypatch)
    assert main(["compile", "--project", "Acme Ops", "--seed", "1", "--no-colour"]) == 0
    assert "src/acme-ops/allocator.c" in capsys.readouterr().out


def test_fail_exits_non_zero(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """``--fail`` ends the performance as a failure."""
    _silence(monkeypatch)
    assert main(["install", "--style", "pip", "--fail", "--seed", "1", "--no-colour"]) == 1
    output = capsys.readouterr().out
    assert "ERROR: failed to fetch the package index" in output
    assert "✗ install failed" in output


def test_friday_stops_at_99(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """Friday mode collapses at 99 percent."""
    _silence(monkeypatch)
    assert main(["compile", "--mode", "friday", "--seed", "1", "--no-colour"]) == 1
    output = capsys.readouterr().out
    assert "[ 99%]" in output
    assert "stopped at 99%" in output


def test_panic_recovers(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """Panic mode escalates and then announces a recovery."""
    _silence(monkeypatch)
    assert main(["deploy", "--style", "docker", "--mode", "panic", "--seed", "1", "--no-colour"]) == 0
    output = capsys.readouterr().out
    assert "error: supervisor reported a fault" in output
    assert "automatic recovery completed" in output
    assert "Successfully tagged lumen:latest" in output


def test_modes_leave_a_trace(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """Each optional mode adds its own kind of line."""
    _silence(monkeypatch)
    expected = {"legacy": "2003 ABI", "enterprise": "CAB-1042", "hollywood": "LIVE FROM THE BUILD CLUSTER", "meeting": "stakeholder joined"}
    for mode, needle in expected.items():
        assert main(["test", "--mode", mode, "--seed", "2", "--no-colour"]) == 0
        assert needle in capsys.readouterr().out


def test_warnings_flag(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """``--warnings`` adds warning lines to a style that is otherwise clean."""
    _silence(monkeypatch)
    assert main(["compile", "--style", "gcc", "--warnings", "--seed", "3", "--no-colour"]) == 0
    assert "warning:" in capsys.readouterr().out


def test_every_style_succeeds(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """Every named style prints a performance and exits zero."""
    _silence(monkeypatch)
    for command, styles in STYLES.items():
        for style in styles:
            assert main([command, "--style", style, "--seed", "4", "--no-colour"]) == 0
            assert capsys.readouterr().out.strip()


def test_random_mixes_commands(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """Random mode announces more than one act."""
    _silence(monkeypatch)
    assert main(["random", "--seed", "5", "--no-colour"]) == 0
    output = capsys.readouterr().out
    assert output.count("--- ") >= 3


def test_unknown_style_is_rejected() -> None:
    """A style from another command is rejected."""
    with pytest.raises(SystemExit) as caught:
        main(["compile", "--style", "pytest"])
    assert caught.value.code == 2


def test_forever_and_duration_conflict(capsys: pytest.CaptureFixture[str]) -> None:
    """Duration and forever cannot both be set."""
    assert main(["compile", "--forever", "--duration", "5m"]) == 2
    assert "not both" in capsys.readouterr().err


def test_duration_still_prints_the_ending(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """A duration stops the body and still prints the closing line."""
    _silence(monkeypatch)
    ticks = iter([0.0, 10.0])
    monkeypatch.setattr("lupaxa.terminal_theatre.performance.time.monotonic", lambda: next(ticks))
    assert main(["compile", "--duration", "1s", "--seed", "1", "--no-colour"]) == 0
    output = capsys.readouterr().out
    assert "Resolving build dependencies" not in output
    assert "Build finished in 1.00s" in output


def test_interrupt_returns_130(monkeypatch: pytest.MonkeyPatch) -> None:
    """An interrupt ends the performance without claiming success."""

    def _interrupted(_seconds: float) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr("lupaxa.terminal_theatre.performance.time.sleep", _interrupted)
    assert main(["compile", "--seed", "1", "--no-colour"]) == 130
