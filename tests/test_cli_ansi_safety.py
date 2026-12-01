import os

import pytest

from thaipixel import cli


def _terminal_size(columns):
    return lambda: os.terminal_size((columns, 24))


def test_redirected_ansi_mode_has_no_escape_sequences(capsys, monkeypatch):
    monkeypatch.setenv("TERM", "xterm-256color")
    assert cli.main(["สวัสดี", "--mode", "ansi"]) == 0
    output = capsys.readouterr().out
    assert "\x1b[" not in output
    assert any(char in output for char in "█▀▄")


def test_ansi_width_is_clamped_and_warning_uses_stderr(capsys, monkeypatch):
    monkeypatch.setattr(cli.shutil, "get_terminal_size", _terminal_size(40))
    assert cli.main(["test", "--mode", "ansi", "--pixel-cols", "500"]) == 0
    captured = capsys.readouterr()
    assert "clamped --pixel-cols from 500 to 38" in captured.err
    assert max(map(len, captured.out.rstrip().splitlines())) <= 38


def test_thai_cell_glyphs_warn_without_crashing(capsys):
    assert cli.main(["test", "--mode", "ansi", "--cell-glyphs", "นกเกต"]) == 0
    captured = capsys.readouterr()
    assert "combining characters" in captured.err
    assert captured.out.strip()


def test_combining_cell_glyph_is_preserved_and_warned(capsys):
    glyphs = "ก่"
    assert cli.main(["test", "--mode", "ansi", "--cell-glyphs", glyphs]) == 0
    captured = capsys.readouterr()
    assert "combining characters" in captured.err
    assert captured.out.strip()


def test_safe_mode_is_plain_clamped_and_uses_block_glyphs(capsys, monkeypatch):
    monkeypatch.setattr(cli.shutil, "get_terminal_size", _terminal_size(32))
    assert cli.main([
        "test", "--mode", "ansi", "--safe", "--pixel-cols", "80",
        "--cell-glyphs", "ก่",
    ]) == 0
    captured = capsys.readouterr()
    assert "\x1b[" not in captured.out
    assert max(map(len, captured.out.rstrip().splitlines())) <= 30
    assert any(char in captured.out for char in "█▀▄")


def test_ansi_output_ends_with_reset(capsys, monkeypatch):
    monkeypatch.setenv("TERM", "xterm-256color")
    monkeypatch.setattr(cli, "_supports_ansi", lambda stream: True)
    assert cli.main(["test", "--mode", "ansi", "--pixel-cols", "20"]) == 0
    output = capsys.readouterr().out
    assert "\x1b[" in output
    assert output.endswith("\x1b[0m")
    assert "\x1b[?25l" not in output
    assert "\x1b[?1049h" not in output


def test_ansi_art_and_warnings_use_separate_streams(capsys, monkeypatch):
    monkeypatch.setenv("TERM", "xterm-256color")
    monkeypatch.setattr(cli, "_supports_ansi", lambda stream: True)
    monkeypatch.setattr(cli.shutil, "get_terminal_size", _terminal_size(40))
    assert cli.main(["test", "--mode", "ansi", "--pixel-cols", "500"]) == 0
    captured = capsys.readouterr()
    assert "\x1b[" in captured.out
    assert "Warning: clamped" in captured.err
    assert "█" not in captured.err
    assert "\x1b[" not in captured.err


def test_plain_and_no_ansi_are_aliases(capsys):
    for option in ("--plain", "--no-ansi"):
        assert cli.main(["test", "--mode", "ansi", option]) == 0
        assert "\x1b[" not in capsys.readouterr().out


def test_ansi_output_file_contains_no_escape_sequences(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli, "_supports_ansi", lambda stream: True)
    output_file = tmp_path / "ansi-output.txt"
    assert cli.main(["test", "--mode", "ansi", "--output", str(output_file)]) == 0
    content = output_file.read_text(encoding="utf-8")
    captured = capsys.readouterr()
    assert "\x1b[" not in content
    assert captured.out == ""
    assert f"saved text {output_file}" in captured.err


def test_reset_is_attempted_if_ansi_write_fails(monkeypatch):
    class PartialWriter:
        def __init__(self):
            self.writes = []

        def write(self, value):
            self.writes.append(value)
            if value != "\x1b[0m":
                raise OSError("simulated broken pipe")

        def flush(self):
            pass

    writer = PartialWriter()
    monkeypatch.setattr(cli.sys, "stdout", writer)
    with pytest.raises(OSError, match="simulated broken pipe"):
        cli._write_ansi_art("partial art", use_ansi=True)
    assert "\x1b[0m" in writer.writes


def test_ansi_detection_rejects_missing_or_dumb_term(monkeypatch):
    class Tty:
        def isatty(self):
            return True

    monkeypatch.delenv("TERM", raising=False)
    assert not cli._supports_ansi(Tty())
    monkeypatch.setenv("TERM", "dumb")
    assert not cli._supports_ansi(Tty())


def test_windows_without_windows_terminal_session_is_plain(monkeypatch):
    class Tty:
        def isatty(self):
            return True

    monkeypatch.setattr(cli.sys, "platform", "win32")
    monkeypatch.setenv("TERM", "xterm-256color")
    monkeypatch.delenv("WT_SESSION", raising=False)
    assert not cli._supports_ansi(Tty())


def test_windows_terminal_session_enables_ansi_without_term(monkeypatch):
    class Tty:
        def isatty(self):
            return True

    monkeypatch.setattr(cli.sys, "platform", "win32")
    monkeypatch.delenv("TERM", raising=False)
    monkeypatch.setenv("WT_SESSION", "test-session")
    assert cli._supports_ansi(Tty())
    monkeypatch.setenv("TERM", "dumb")
    assert not cli._supports_ansi(Tty())