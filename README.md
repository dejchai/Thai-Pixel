# Thai-Pixel

Turn Thai text into pixel art as a PNG or terminal output. Use the command line or the Python API.

## Install

Install this checkout with Thai shaping support:

```powershell
python -m pip install -e ".[thai-shaping]"
```

The `thai-shaping` extra installs `uharfbuzz` and `freetype-py`. Pillow is installed as a required dependency. To run the test suite too, install the `test` extra:

```powershell
python -m pip install -e ".[thai-shaping,test]"
```

## Quick start

The CLI command is `thaipixel`. You can also run it as `python -m thaipixel`:

```powershell
python -m thaipixel "สวัสดี" --mode image --palette unix-green --output greeting.png
python -m thaipixel "สวัสดี" --mode ansi --palette unix-green
python -m thaipixel "สวัสดี" --mode text
```

The default mode is `ansi`. Image mode saves a PNG (`out.png` by default); text and ansi modes print terminal art unless `--output` names a text file.

## Palettes

Use `--palette NAME` to select a color gradient. The gallery shows every built-in palette and its endpoint colors:

![Thai-Pixel palette gallery](docs/images/palette-gallery.svg)

Available names are `neon-yellow-pink`, `cyan-white`, `green-purple`, `mono-white`, `unix-green`, `amber-crt`, `cga`, `commodore`, `gameboy`, and `ice-terminal`.

Image output uses the palette colors across the rendered text. ANSI mode emits terminal color codes; plain text mode is monochrome. For the classic green-terminal look, use `--palette unix-green`.

## CLI options

- `--pixel-cols N` sets the pixel grid width. For terminal output, the width may be clamped to fit the current terminal.
- `--output-width N` sets the final PNG width in pixels. It is available only in image mode; text and ansi modes reject it. Use `--pixel-cols` for terminal output.
- `--palette NAME` selects one of the built-in palettes.
- `--glitch VALUE` applies image glitching. Use `--seed INTEGER` to make glitch output reproducible.
- `--glitch-text off|rgb|full` selects terminal glitch styling.
- ANSI mode emits color only when stdout is an interactive terminal with ANSI support. Redirected output and unsupported terminals receive plain text.
- `--plain` or `--no-ansi` disables colors in ANSI mode. `--safe` also clamps the width and uses the built-in block glyphs instead of `--cell-glyphs`.
- ANSI-mode `--pixel-cols` is clamped to the terminal width minus two columns; a warning is written to stderr. Thai or combining characters in `--cell-glyphs` also produce a cursor-safety warning.
- `--output PATH` saves a PNG in image mode or a UTF-8 text file in text/ansi mode. ANSI mode writes plain text to files.

Example with a fixed glitch seed:

```powershell
python -m thaipixel "สวัสดี" --mode image --glitch 0.5 --seed 1 --output greeting.png
```

Run `python -m thaipixel --help` to see the complete option list and examples.

## Fonts

Thai-Pixel bundles two licensed fonts in `thaipixel/fonts/`:

- `sarabun-bold` is the default and uses `Sarabun-Bold.ttf`.
- `noto-sans-thai` uses `NotoSansThai.ttf`.

Choose a bundled font with `--font`:

```powershell
python -m thaipixel "ยินดีต้อนรับ" --mode image --font noto-sans-thai --output welcome.png
```

To try another Thai-capable TrueType or OpenType font, pass its path with `--font-path`:

```powershell
python -m thaipixel "สวัสดี" --mode image --font-path "C:\Fonts\MyThaiFont.ttf" --output custom-font.png
```

Use either `--font` or `--font-path`, not both. Thai-Pixel uses the selected or bundled font and does not silently substitute a system font. The bundled fonts include their license files.

## Terminal characters

Text and ansi modes normally use `█`, `▀`, and `▄` to represent pixels. Use `--cell-glyphs` to cycle letters or numbers through filled cells:

```powershell
python -m thaipixel "สวัสดี" --mode text --cell-glyphs "กขฮ๑"
```

A monospace terminal font helps keep columns aligned. Thai characters can have different display widths in proportional fonts and chat clients, so results may wrap or shift when pasted into those services.

## Python API

```python
from thaipixel import render_image, render_text, render_thai

image = render_image("สวัสดี", palette="unix-green", output_width=1200)
image.save("greeting.png")

ansi_art = render_thai("สวัสดี", mode="ansi", palette="amber-crt")
plain_art = render_text("สวัสดี", use_color=False)
```

`render_image` returns a Pillow RGB image. `render_text` returns a string; set `use_color=False` for plain monochrome output. `render_thai` selects image, text, or ansi mode and forwards supported renderer options. You can also pass `color_top` and `color_bottom` to set custom gradient endpoint colors; explicit colors take precedence over `palette`.

## Development and environment notes

Run the tests from the project checkout with:

```powershell
python -m pytest tests/ -q
```

Confirm that Python imports this checkout when working with multiple environments:

```powershell
python -c "import thaipixel; print(thaipixel.__file__)"
```

In the validation environment for this checkout, Pillow 13.0.0 does not include RAQM. Tests there exercise the HarfBuzz fallback; the RAQM-enabled path has not been confirmed in that environment.

Known test issue in this checkout: a verbose pytest run (`-v`) can trigger an internal error in `test_terminal_width_is_clamped`, whose `shutil.get_terminal_size` mock does not accept the `fallback` keyword. Use `-q` until that test is corrected.

## FIGlet banners

Banner mode creates multi-line FIGlet-style text independently of pixel rendering. Install its optional dependency and select a font with `--banner-font`:

```powershell
python -m pip install -e ".[banner]"
python -m thaipixel "ASCII SHADOW" --mode banner --banner-font ansi_shadow
```

Use `--output banner.txt` to save the result as plain UTF-8 text. Banner mode defaults to the `ansi_shadow` font; choose another installed FIGlet font with `--banner-font` and adjust wrapping with `--banner-width`.
