"""Rendering functions for Thai pixel text art."""

import shutil
import sys
from typing import Optional, Tuple, Union

from PIL import Image, ImageDraw, ImageFont

from .palette import resolve_palette

RGBColor = Tuple[int, int, int]
RenderedText = Union[str, Image.Image]


def _render_mask_pillow_raqm(text: str, font_path: str, font_size: int = 400) -> Image.Image:
    font = ImageFont.truetype(font_path, font_size, layout_engine=ImageFont.Layout.RAQM)
    scratch = Image.new("L", (10, 10))
    left, top, right, bottom = ImageDraw.Draw(scratch).textbbox((0, 0), text, font=font)
    pad_x, pad_y = 40, 80
    mask = Image.new("L", (max(1, right-left+2*pad_x), max(1, bottom-top+2*pad_y)), 0)
    ImageDraw.Draw(mask).text((pad_x-left, pad_y-top), text, font=font, fill=255)
    return mask


def _render_mask(text: str, font_path: Optional[str], font_size: int = 400,
                 font_name: str = "sarabun-bold") -> Image.Image:
    from .shaping import find_thai_font, has_raqm, render_mask_shaped
    resolved = find_thai_font(font_path, font_name)
    if has_raqm():
        return _render_mask_pillow_raqm(text, resolved, font_size)
    try:
        return render_mask_shaped(text, resolved, font_size)
    except ImportError as error:
        raise RuntimeError("Thai shaping unavailable. Install optional support with 'python -m pip install thaipixel[thai-shaping]'. No Pillow rebuild needed.") from error


def _fit_pixel_cols(pixel_cols: int) -> int:
    return min(pixel_cols, max(1, shutil.get_terminal_size().columns - 2))


def _trim_grid(grid):
    if not grid or not grid[0]:
        return grid
    ys = [y for y, row in enumerate(grid) if any(value >= 40 for value in row)]
    xs = [x for x in range(len(grid[0])) if any(grid[y][x] >= 40 for y in range(len(grid)))]
    if not xs or not ys:
        return grid
    return [row[xs[0]:xs[-1]+1] for row in grid[ys[0]:ys[-1]+1]]


def _to_pixel_grid(mask: Image.Image, pixel_cols: int, vertical_scale: float = 2.0):
    if pixel_cols <= 0:
        raise ValueError("pixel_cols must be greater than zero")
    width, height = mask.size
    rows = max(2, int(pixel_cols * (height / width) * vertical_scale))
    rows += rows % 2
    return mask.resize((pixel_cols, rows), Image.Resampling.BOX), pixel_cols, rows


def _mix_color(left: RGBColor, right: RGBColor, x: int, width: int) -> RGBColor:
    ratio = x / max(1, width - 1)
    return tuple(round(a * (1-ratio) + b * ratio) for a, b in zip(left, right))


def render_image(text: str, font_path: Optional[str] = None, pixel_cols: int = 120,
                 output_width: int = 1200, color_top: Optional[RGBColor] = None,
                 color_bottom: Optional[RGBColor] = None, palette: Optional[str] = None,
                 bg: RGBColor = (0, 0, 0), glitch: float = 0.0,
                 glitch_slices: int = 8, seed: Optional[int] = None,
                 font_name: str = "sarabun-bold") -> Image.Image:
    """Render text as a nearest-neighbor scaled RGB image."""
    if output_width <= 0:
        raise ValueError("output_width must be greater than zero")
    from .glitch import apply_glitch
    color_top, color_bottom = resolve_palette(palette, color_top, color_bottom)
    small, cols, rows = _to_pixel_grid(_render_mask(text, font_path, font_name=font_name), pixel_cols, 1.0)
    image = Image.new("RGB", (cols, rows), bg)
    pixels, coverage = image.load(), small.load()
    for y in range(rows):
        for x in range(cols):
            if coverage[x, y] >= 40:
                pixels[x, y] = _mix_color(color_top, color_bottom, x, cols)
    if glitch > 0:
        image = apply_glitch(image, glitch, glitch_slices, seed=seed)
    out_h = max(1, round(rows * output_width / cols))
    return image.resize((output_width, out_h), Image.Resampling.NEAREST)


def _quality_check(grid, terminal_width: int, text: str = "") -> Optional[str]:
    if not grid:
        return "render produced no rows"
    if any(len(row) > terminal_width for row in grid):
        return f"a rendered row exceeds terminal width {terminal_width}"
    if len(grid) > 2 and (not any(grid[0]) or not any(grid[-1])):
        return "empty rows remain at the top or bottom"
    h, w = len(grid), len(grid[0])
    density = sum(value >= 90 for row in grid for value in row) / max(1, h*w)
    # Short single glyphs can naturally exceed the phrase-level density target.
    if len(text.strip()) > 2 and not 0.15 <= density <= 0.70:
        return f"pixel density {density:.0%} is outside the 15%-70% usable range"
    return None


def render_text(text: str, font_path: Optional[str] = None, pixel_cols: int = 80,
                color_top: Optional[RGBColor] = None, color_bottom: Optional[RGBColor] = None,
                palette: Optional[str] = None, use_color: bool = True,
                glitch_text: str = "off", glitch_strength: float = 0.5,
                seed: Optional[int] = None, font_name: str = "sarabun-bold",
                cell_glyphs: Optional[str] = None) -> str:
    """Render text with half-blocks or a repeating caller-provided cell glyph set."""
    import random
    import unicodedata

    rng = random if seed is None else random.Random(seed)
    if glitch_text not in ("off", "rgb", "full"):
        raise ValueError("glitch_text must be 'off', 'rgb', or 'full'")
    if pixel_cols <= 0:
        raise ValueError("pixel_cols must be greater than zero")
    if cell_glyphs is not None and (
        not cell_glyphs
        or any(
            unicodedata.category(char)[0] not in ("L", "N")
            or unicodedata.east_asian_width(char) in ("W", "F")
            for char in cell_glyphs
        )
    ):
        raise ValueError("cell_glyphs must contain only letters or numbers, with no spaces or marks")
    fitted = _fit_pixel_cols(pixel_cols)
    if fitted != pixel_cols:
        print(f"clamped pixel-cols {pixel_cols} -> {fitted} to fit terminal", file=sys.stderr)
    color_top, color_bottom = resolve_palette(palette, color_top, color_bottom)
    small, cols, rows = _to_pixel_grid(_render_mask(text, font_path, font_name=font_name), fitted)
    pix = small.load()
    grid = _trim_grid([[pix[x, y] for x in range(cols)] for y in range(rows)])
    if not grid or not grid[0]:
        raise ValueError("render produced no visible pixels")
    cols = len(grid[0])
    paired = []
    for y in range(0, len(grid), 2):
        top = grid[y]
        bottom = grid[y+1] if y+1 < len(grid) else [0] * cols
        paired.append([max(top[x], bottom[x]) for x in range(cols)])
    reason = _quality_check(paired, fitted, text)
    if reason:
        print(f"ThaiPixel quality check failed: {reason}", file=sys.stderr)
        raise ValueError(reason)
    if glitch_text == "full":
        for _ in range(int(6 * glitch_strength) + 2):
            y = rng.randrange(len(grid))
            shift = rng.randint(-8, 8)
            row = grid[y]
            shifted = [0] * cols
            for x, value in enumerate(row):
                if 0 <= x+shift < cols:
                    shifted[x+shift] = value
            grid[y] = shifted
    red, cyan, reset = "\x1b[38;2;255;0;0m", "\x1b[38;2;0;255;255m", "\x1b[0m"
    lines = []
    for y in range(0, len(grid), 2):
        top = grid[y]
        bottom = grid[y+1] if y+1 < len(grid) else [0] * cols
        parts = []
        for x in range(cols):
            a, b = top[x] >= 90, bottom[x] >= 90
            if cell_glyphs is not None:
                glyph = cell_glyphs[((y // 2) * cols + x) % len(cell_glyphs)] if a or b else " "
            else:
                glyph = "█" if a and b else "▀" if a else "▄" if b else " "
            if not use_color:
                parts.append(glyph)
                continue
            color = _mix_color(color_top, color_bottom, x, cols)
            main = f"\x1b[38;2;{color[0]};{color[1]};{color[2]}m"
            edge = glyph != " " and (x == 0 or top[x-1] < 40 or bottom[x-1] < 40)
            right_edge = glyph != " " and x+1 < cols and top[x+1] < 40 and bottom[x+1] < 40
            if glitch_text in ("rgb", "full") and edge:
                parts.append(f"{red}{glyph}{main}")
            elif glitch_text in ("rgb", "full") and right_edge:
                parts.append(f"{cyan}{glyph}{main}")
            else:
                parts.append(f"{main}{glyph}")
        line = "".join(parts)
        lines.append(f"{line}{reset}" if use_color else line)
    return "\n".join(lines)


def render_thai(text: str, mode: str = "image", **kwargs) -> RenderedText:
    """Render Thai text as an image, ANSI string, or plain text string."""
    if mode == "image":
        return render_image(text, **kwargs)
    if mode in ("text", "ansi"):
        return render_text(text, use_color=(mode == "ansi"), **kwargs)
    raise ValueError("mode must be 'image', 'text', or 'ansi'")
