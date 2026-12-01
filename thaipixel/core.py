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


def _render_glyph_pattern_image(mask: Image.Image, pixel_cols: int, output_width: int,
                               color_top: RGBColor, color_bottom: RGBColor,
                               bg: RGBColor, cell_glyphs: str,
                               font_path: Optional[str], font_name: str) -> Image.Image:
    """Fill the rendered text silhouette with a clipped, repeating text pattern."""
    if not cell_glyphs or not cell_glyphs.strip():
        raise ValueError("cell_glyphs must contain at least one visible character")
    small, cols, rows = _to_pixel_grid(mask, pixel_cols, 1.0)
    out_h = max(1, round(rows * output_width / cols))
    size = (output_width, out_h)
    shape = small.point(lambda value: 255 if value >= 40 else 0).resize(
        size, Image.Resampling.NEAREST
    )

    from .shaping import find_thai_font
    resolved_font = find_thai_font(font_path, font_name)
    font_size = max(10, round(output_width / 40))
    font = ImageFont.truetype(resolved_font, font_size)
    pattern = Image.new("L", size, 0)
    draw = ImageDraw.Draw(pattern)
    pattern_width = max(1.0, draw.textlength(cell_glyphs, font=font))
    repeats = max(2, int(output_width / pattern_width) + 3)
    row_text = cell_glyphs * repeats
    ascent, descent = font.getmetrics()
    line_height = max(1, ascent + descent)
    for row, y in enumerate(range(-line_height, out_h + line_height, line_height)):
        x = -pattern_width / 2 if row % 2 else 0
        draw.text((round(x), y), row_text, font=font, fill=255)

    image = Image.new("RGB", size, bg)
    shape_pixels, pattern_pixels, output = shape.load(), pattern.load(), image.load()
    for y in range(out_h):
        for x in range(output_width):
            alpha = shape_pixels[x, y] * pattern_pixels[x, y] // 255
            if alpha:
                color = _mix_color(color_top, color_bottom, x, output_width)
                output[x, y] = tuple(
                    round(bg[channel] * (1 - alpha / 255) + color[channel] * alpha / 255)
                    for channel in range(3)
                )
    return image


def _add_drop_shadow(image: Image.Image, bg: RGBColor, pixel_cols: int,
                     shadow_colors: Optional[Tuple[RGBColor, RGBColor]] = None) -> Image.Image:
    """Add a down-right silhouette shadow while keeping the requested canvas size."""
    from PIL import ImageChops

    width, height = image.size
    offset = max(2, round(width / max(1, pixel_cols) * 2))
    mask = ImageChops.difference(image, Image.new("RGB", image.size, bg)).convert("L")
    mask = mask.point(lambda value: 255 if value >= 10 else 0)
    expanded_mask = Image.new("L", (width + offset, height + offset), 0)
    expanded_mask.paste(mask, (offset, offset))
    canvas = Image.new("RGB", expanded_mask.size, bg)
    shade = tuple(round(channel * 0.35 + 24) for channel in bg)
    shadow_color = Image.new("RGB", expanded_mask.size, shade)
    if shadow_colors is not None:
        shadow_pixels = shadow_color.load()
        mask_pixels = expanded_mask.load()
        for y in range(expanded_mask.height):
            for x in range(expanded_mask.width):
                if mask_pixels[x, y]:
                    shadow_pixels[x, y] = _mix_color(
                        shadow_colors[0], shadow_colors[1], min(x, width - 1), width
                    )
    canvas.paste(shadow_color, mask=expanded_mask)
    canvas.paste(image, (0, 0))
    return canvas.resize((width, height), Image.Resampling.LANCZOS)


def render_image(text: str, font_path: Optional[str] = None, pixel_cols: int = 120,
                 output_width: int = 1200, color_top: Optional[RGBColor] = None,
                 color_bottom: Optional[RGBColor] = None, palette: Optional[str] = None,
                 bg: RGBColor = (0, 0, 0), glitch: float = 0.0,
                 glitch_slices: int = 8, seed: Optional[int] = None,
                 font_name: str = "sarabun-bold",
                 cell_glyphs: Optional[str] = None,
                 shadow: bool = False, shadow_palette: Optional[str] = None) -> Image.Image:
    """Render text as a nearest-neighbor scaled RGB image."""
    if output_width <= 0:
        raise ValueError("output_width must be greater than zero")
    if shadow_palette is not None and not shadow:
        raise ValueError("shadow_palette requires shadow=True")
    from .glitch import apply_glitch
    color_top, color_bottom = resolve_palette(palette, color_top, color_bottom)
    shadow_colors = resolve_palette(shadow_palette) if shadow_palette is not None else None
    mask = _render_mask(text, font_path, font_name=font_name)
    if cell_glyphs is not None:
        image = _render_glyph_pattern_image(
            mask, pixel_cols, output_width, color_top, color_bottom,
            bg, cell_glyphs, font_path, font_name,
        )
        if shadow:
            image = _add_drop_shadow(image, bg, pixel_cols, shadow_colors)
        if glitch > 0:
            image = apply_glitch(image, glitch, glitch_slices, seed=seed)
        return image

    small, cols, rows = _to_pixel_grid(mask, pixel_cols, 1.0)
    image = Image.new("RGB", (cols, rows), bg)
    pixels, coverage = image.load(), small.load()
    for y in range(rows):
        for x in range(cols):
            if coverage[x, y] >= 40:
                pixels[x, y] = _mix_color(color_top, color_bottom, x, cols)
    if shadow:
        image = _add_drop_shadow(image, bg, pixel_cols, shadow_colors)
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
                cell_glyphs: Optional[str] = None,
                allow_combining_glyphs: bool = False,
                shadow: bool = False, shadow_palette: Optional[str] = None) -> str:
    """Render text with half-blocks or a repeating caller-provided cell glyph set."""
    import random
    import unicodedata

    rng = random if seed is None else random.Random(seed)
    if glitch_text not in ("off", "rgb", "full"):
        raise ValueError("glitch_text must be 'off', 'rgb', or 'full'")
    if pixel_cols <= 0:
        raise ValueError("pixel_cols must be greater than zero")
    if shadow_palette is not None and not shadow:
        raise ValueError("shadow_palette requires shadow=True")
    if cell_glyphs is not None and (
        not cell_glyphs
        or any(
            (
                unicodedata.category(char)[0] not in ("L", "N")
                and not (
                    allow_combining_glyphs
                    and (
                        unicodedata.combining(char) != 0
                        or unicodedata.category(char).startswith("M")
                    )
                )
            )
            or unicodedata.east_asian_width(char) in ("W", "F")
            for char in cell_glyphs
        )
    ):
        raise ValueError("cell_glyphs must contain only letters or numbers, with no spaces or marks")
    fitted = (max(1, _fit_pixel_cols(pixel_cols + 2) - 2)
              if shadow else _fit_pixel_cols(pixel_cols))
    if fitted != pixel_cols:
        print(f"clamped pixel-cols {pixel_cols} -> {fitted} to fit terminal", file=sys.stderr)
    color_top, color_bottom = resolve_palette(palette, color_top, color_bottom)
    shadow_colors = resolve_palette(shadow_palette) if shadow_palette is not None else None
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
    shadow_grid = None
    if shadow:
        source_rows, source_cols = len(grid), cols
        foreground_grid = [[0] * (source_cols + 2) for _ in range(source_rows + 2)]
        shadow_grid = [[0] * (source_cols + 2) for _ in range(source_rows + 2)]
        for source_y, row in enumerate(grid):
            for source_x, value in enumerate(row):
                foreground_grid[source_y][source_x] = value
                if value >= 40:
                    shadow_grid[source_y + 2][source_x + 2] = value
        grid = foreground_grid
        cols = source_cols + 2
    red, cyan, reset = "\x1b[38;2;255;0;0m", "\x1b[38;2;0;255;255m", "\x1b[0m"
    shadow_color = "\x1b[38;2;70;70;70m"
    lines = []
    for y in range(0, len(grid), 2):
        top = grid[y]
        bottom = grid[y+1] if y+1 < len(grid) else [0] * cols
        parts = []
        for x in range(cols):
            a, b = top[x] >= 90, bottom[x] >= 90
            shadow_only = (not a and not b and shadow_grid is not None
                           and (shadow_grid[y][x] >= 90
                                or (y + 1 < len(shadow_grid) and shadow_grid[y + 1][x] >= 90)))
            if shadow_only:
                glyph = chr(9617)
            elif cell_glyphs is not None:
                glyph = cell_glyphs[((y // 2) * cols + x) % len(cell_glyphs)] if a or b else " "
            else:
                glyph = "█" if a and b else "▀" if a else "▄" if b else " "
            if not use_color:
                parts.append(glyph)
                continue
            color = _mix_color(color_top, color_bottom, x, cols)
            if shadow_only and shadow_colors is not None:
                shadow_color_at_x = _mix_color(shadow_colors[0], shadow_colors[1], x, cols)
                main = f"\x1b[38;2;{shadow_color_at_x[0]};{shadow_color_at_x[1]};{shadow_color_at_x[2]}m"
            elif shadow_only:
                main = shadow_color
            else:
                main = f"\x1b[38;2;{color[0]};{color[1]};{color[2]}m"
            edge = glyph != " " and (x == 0 or top[x-1] < 40 or bottom[x-1] < 40)
            right_edge = glyph != " " and x+1 < cols and top[x+1] < 40 and bottom[x+1] < 40
            if not shadow_only and glitch_text in ("rgb", "full") and edge:
                parts.append(f"{red}{glyph}{main}")
            elif not shadow_only and glitch_text in ("rgb", "full") and right_edge:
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
