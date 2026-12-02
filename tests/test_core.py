from PIL import Image
import pytest

from thaipixel import render_thai
from thaipixel.cli import main


def test_image_has_requested_width():
    image = render_thai("แพ้ = ชนะ", mode="image", pixel_cols=50, output_width=500)
    assert isinstance(image, Image.Image)
    assert image.size[0] == 500


def test_plain_text_contains_only_blocks_and_spaces():
    text = render_thai("แพ้ = ชนะ", mode="text", pixel_cols=60)
    assert isinstance(text, str)
    assert set(text.replace("\n", "")) <= set("█▀▄ ")


def test_cli_can_use_thai_characters_for_filled_cells(capsys):
    result = main(["สวัสดี", "--mode", "text", "--cell-glyphs", "กขฮ๑", "--pixel-cols", "40"])

    captured = capsys.readouterr()
    assert result == 0
    assert captured.out.strip()
    assert set(captured.out.replace("\n", "")) <= set("กขฮ๑ ")


def test_cell_glyphs_reject_combining_marks():
    with pytest.raises(ValueError, match="cell_glyphs must contain only letters or numbers"):
        render_thai("สวัสดี", mode="text", cell_glyphs="ก่")


def test_more_pixel_columns_increase_vertical_detail():
    narrow = render_thai("แพ้ = ชนะ", mode="text", pixel_cols=40)
    wide = render_thai("แพ้ = ชนะ", mode="text", pixel_cols=80)
    assert len(wide.splitlines()) > len(narrow.splitlines())


def test_palette_is_used_for_ansi_text():
    text = render_thai("ก", mode="ansi", pixel_cols=20, palette="cyan-white")
    assert "38;2;0;255;255m" in text


def test_unknown_palette_is_rejected():
    with pytest.raises(ValueError, match="unknown palette"):
        render_thai("ก", mode="text", palette="missing")


def test_invalid_pixel_width_is_rejected():
    with pytest.raises(ValueError, match="pixel_cols"):
        render_thai("ก", mode="text", pixel_cols=0)


def test_bad_mode_is_rejected():
    with pytest.raises(ValueError, match="mode"):
        render_thai("ก", mode="wrong")


def test_cli_suggests_palette_for_blue_white(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["ชนะ = thaipixel", "--mode", "image", "--palette", "blue-white"])

    error = capsys.readouterr().err
    assert exit_info.value.code == 2
    assert "Did you mean 'cyan-white'?" in error
    assert "thaipixel --help" in error


def test_cli_suggests_corrected_option(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["text", "--pixel-columns", "100"])

    error = capsys.readouterr().err
    assert exit_info.value.code == 2
    assert "did you mean --pixel-cols?" in error


def test_cli_rejects_non_positive_pixel_width(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["text", "--pixel-cols", "0"])

    error = capsys.readouterr().err
    assert exit_info.value.code == 2
    assert "must be greater than zero" in error
    assert "positive value such as 100" in error


def test_cli_help_lists_palettes_and_examples(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    help_text = capsys.readouterr().out
    assert exit_info.value.code == 0
    assert "cyan-white" in help_text
    assert "Examples:" in help_text
    assert 'thaipixel "แพ้ = ชนะ" --mode text --glitch-text rgb --font noto-sans-thai --cell-glyphs "x"' in help_text


def test_cli_can_select_bundled_noto_sans_thai(capsys):
    result = main(["สวัสดี", "--mode", "text", "--font", "noto-sans-thai", "--pixel-cols", "40"])

    captured = capsys.readouterr()
    assert result == 0
    assert captured.out.strip()
    assert "error:" not in captured.err

def test_cli_suggests_existing_folder_for_save_error(tmp_path, capsys):
    output = tmp_path / "missing" / "image.png"
    result = main(["text", "--mode", "image", "--output", str(output)])

    error = capsys.readouterr().err
    assert result == 1
    assert "could not save image" in error
    assert "existing writable folder" in error

def test_cli_rejects_output_width_in_ansi_mode(tmp_path):
    output = tmp_path / "ansi.txt"
    with pytest.raises(SystemExit) as exit_info:
        main(["สรุป = thaipixel", "--mode", "ansi", "--output", str(output), "--output-width", "200"])

    assert exit_info.value.code == 2
    assert not output.exists()


def test_cli_rejects_output_width_in_text_mode(tmp_path):
    output = tmp_path / "text.txt"
    with pytest.raises(SystemExit) as exit_info:
        main(["สวัสดี", "--mode", "text", "--output", str(output), "--output-width", "200"])

    assert exit_info.value.code == 2
    assert not output.exists()


def test_terminal_width_is_clamped(monkeypatch, capsys):
    import thaipixel.core as core
    monkeypatch.setattr(core.shutil, "get_terminal_size", lambda: type("Terminal", (), {"columns": 40})())
    rendered = render_thai("แพ้ = ชนะ", mode="text", pixel_cols=80)
    assert all(len(line) <= 38 for line in rendered.splitlines())
    assert "clamped pixel-cols 80 -> 38 to fit terminal" in capsys.readouterr().err

def test_thai_render_uses_fallback_without_raqm(monkeypatch):
    import thaipixel.shaping as shaping
    monkeypatch.setattr(shaping, "has_raqm", lambda: False)
    rendered = render_thai("โชคดีที่สุด", mode="text", pixel_cols=64)
    assert set(rendered.replace("\n", "")) <= set("█▀▄ ")


def test_cli_renders_thai_without_raqm(monkeypatch, capsys):
    import thaipixel.shaping as shaping
    monkeypatch.setattr(shaping, "has_raqm", lambda: False)
    result = main(["โชคดีที่สุด", "--mode", "ansi", "--pixel-cols", "64"])
    captured = capsys.readouterr()
    assert result == 0
    assert "\x1b[" not in captured.out
    assert "RAQM is unavailable" not in captured.err
