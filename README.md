# Thai-Pixel

Render Thai text as pixel art for PNG images or terminal output. The package provides a Python API and the `thaipixel` command.

## Install

Python 3.9 or newer is required. Install the package, test tools, and Thai shaping support from this checkout:

```powershell
python -m pip install -e ".[test,thai-shaping]"
```

The `thai-shaping` extra contains `uharfbuzz` and `freetype-py`. Pillow is the runtime imaging dependency. The project bundles Sarabun Bold at `thaipixel/fonts/Sarabun-Bold.ttf` and its `thaipixel/fonts/OFL.txt` license. This bundled font is the default; Thai-Pixel does not silently fall back to system fonts. You may provide a different font explicitly with `font_path`.

## Command line

Render an image, terminal art, or a plain text file:

```powershell
thaipixel "แพ้ = CE+" --mode image --pixel-cols 100 --output-width 1200 --palette cyan-white --output pae.png
thaipixel "แพ้ = CE+" --mode ansi --pixel-cols 80 --glitch-text off
thaipixel "สวัสดี" --mode text --pixel-cols 64 --output greeting.txt
```

`--pixel-cols` controls the render grid resolution. `--output-width` sets the final image width and is available only in image mode. Supplying it with text or ansi mode is an error; use `--pixel-cols` for those modes. Text mode writes plain block characters and spaces. ANSI mode includes terminal color escape codes.

Use `--seed` to make glitch randomness reproducible:

```powershell
thaipixel "สวัสดี" --mode image --glitch 0.5 --seed 1 --output greeting.png
```

Run `thaipixel --help` for all options. The module entry point is also available as `python -m thaipixel ...`.

## Python API

```python
from thaipixel import render_thai, render_text

image = render_thai("แพ้ = CE+", mode="image", pixel_cols=100, output_width=1200)
image.save("pae.png")

ansi_art = render_thai("แพ้ = CE+", mode="ansi", pixel_cols=80)
plain_art = render_thai("แพ้ = CE+", mode="text", pixel_cols=80)

# render_text has no mode parameter. Disable ANSI color for plain text.
plain = render_text("สวัสดี", use_color=False)
```

The public functions are `render_thai`, `render_image`, and `render_text`. `render_thai` selects image, text, or ansi output. `render_image` returns a Pillow RGB image; `render_text` returns a string and takes `use_color` to control ANSI color. Explicit `color_top` and `color_bottom` values take precedence over a named palette.

## Rendering architecture

The CLI in `thaipixel.cli` validates arguments, calls `render_thai`, then writes the result to a file or standard output. `python -m thaipixel` enters through `thaipixel.__main__`; the installed `thaipixel` command is registered in `pyproject.toml`.

Both render paths first create a text mask in `thaipixel.core`. Font selection in `thaipixel.shaping` uses an explicitly supplied `font_path` when provided; otherwise it uses the bundled `thaipixel/fonts/Sarabun-Bold.ttf`. If the requested or bundled font is missing, rendering raises `FileNotFoundError` with guidance. There is no system-font fallback.

When Pillow reports RAQM support, the mask is drawn with Pillow's RAQM layout engine. Otherwise, the HarfBuzz fallback shapes text with `uharfbuzz` and rasterizes glyph IDs with FreeType through `freetype-py`. `shape_text` exposes positioned glyph records, and `render_mask_shaped` draws them into a grayscale mask.

For image output, `render_image` downsamples the mask into a pixel grid, applies the selected palette, optionally applies image glitch effects, then scales the grid to `output_width`. For text and ansi output, `render_text` fits the requested grid width to the terminal, downsamples the mask, and maps each pair of vertical samples to `█`, `▀`, `▄`, or a space. Text mode contains no Thai glyph pixels; ansi mode adds color escape sequences. The `glitch_text` choices are `off`, `rgb`, and `full`. A provided `seed` is passed through to glitch randomness without changing the global random state.

The package also contains `thaipixel.palette` for named colors and `thaipixel.glitch` for image glitch effects. `pixel_cols` is render resolution; `output_width` is final image width.

## Environment and test notes

Environment นี้ทดสอบได้เฉพาะเส้นทาง HarfBuzz fallback (RAQM=False) เท่านั้น เส้นทาง RAQM=True ยังไม่ได้รับการยืนยันบนเครื่องนี้ เพราะ Pillow 13.0.0 จาก wheel มาตรฐานไม่มี RAQM.

Use the same Python environment for installation, commands, and tests. Confirm which checkout is imported with:

```powershell
python -c "import thaipixel; print(thaipixel.__file__)"
python -m pytest tests/ -q
```

Known issue: pytest with `-v` currently triggers an internal error in `test_terminal_width_is_clamped`. That test replaces `shutil.get_terminal_size` with a lambda that does not accept the `fallback` keyword. Run pytest with `-q` only until that test issue is fixed.

## Project layout

```text
thaipixel/
  __init__.py      Public API and version
  __main__.py      python -m entry point
  cli.py           CLI parsing, validation, and output
  core.py          Mask pipeline and image/text/ansi renderers
  shaping.py       Bundled font lookup and shaping support
  palette.py       Named palette resolution
  glitch.py        Image glitch effects
  fonts/           Sarabun-Bold.ttf and OFL.txt
examples/          Usage examples
 tests/             Automated tests
pyproject.toml      Package metadata and dependencies
```
