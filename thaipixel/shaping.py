"""Thai font discovery and HarfBuzz shaping fallback for Pillow without RAQM."""
from __future__ import annotations
import glob
from pathlib import Path
from PIL import Image, features

BUNDLED_FONTS = {
    "sarabun-bold": "Sarabun-Bold.ttf",
    "noto-sans-thai": "NotoSansThai.ttf",
}

def has_raqm() -> bool:
    try:
        return bool(features.check("raqm"))
    except Exception:
        return False

def find_thai_font(font_path=None, font_name="sarabun-bold") -> str:
    """Return an explicit font path or a named font bundled with Thai-Pixel."""
    if font_path is not None:
        requested = Path(font_path).expanduser()
        if requested.is_file():
            return str(requested.resolve())
        raise FileNotFoundError(f"ไม่พบฟอนต์ที่ระบุ: {font_path}")

    if font_name not in BUNDLED_FONTS:
        choices = ", ".join(BUNDLED_FONTS)
        raise ValueError(f"unknown bundled font {font_name!r}; choose one of: {choices}")

    bundled_font = Path(__file__).parent / "fonts" / BUNDLED_FONTS[font_name]
    if bundled_font.is_file():
        return str(bundled_font.resolve())
    raise FileNotFoundError(
        f"ไม่พบไฟล์ฟอนต์ {BUNDLED_FONTS[font_name]} ใน thaipixel/fonts/"
    )
def _shape(text, font_path, font_size):
    import uharfbuzz as hb
    data = Path(font_path).read_bytes()
    font = hb.Font(hb.Face(data))
    hb.ot_font_set_funcs(font)
    if font_size:
        font.scale = (font_size * 64, font_size * 64)
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    if any("\u0e00" <= char <= "\u0e7f" for char in text):
        buffer.script, buffer.direction, buffer.language = "Thai", "ltr", "th"
    hb.shape(font, buffer)
    return buffer.glyph_infos, buffer.glyph_positions

def shape_text(text: str, font_path: str) -> list[dict]:
    """Shape text to positioned glyph IDs in 26.6 pixel units."""
    infos, positions = _shape(text, font_path, 400)
    x = y = 0
    result = []
    for info, pos in zip(infos, positions):
        result.append({"glyph_id": int(info.codepoint), "x": x + int(pos.x_offset), "y": y + int(pos.y_offset), "advance": int(pos.x_advance), "cluster": int(info.cluster)})
        x += int(pos.x_advance)
        y += int(pos.y_advance)
    return result

def render_mask_shaped(text: str, font_path: str, font_size: int = 400) -> Image.Image:
    """Rasterize shaped glyph IDs with FreeType into a white-on-black mask."""
    import freetype
    import uharfbuzz as hb
    face = freetype.Face(font_path)
    face.set_char_size(font_size * 64)
    infos, positions = _shape(text, font_path, face.size.x_ppem)
    pen_x = pen_y = 0
    placements = []
    min_x, max_x = 0, 0
    min_y, max_y = 0, font_size * 64
    for info, pos in zip(infos, positions):
        face.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_NORMAL)
        slot, bitmap = face.glyph, face.glyph.bitmap
        w, h, pitch = int(bitmap.width), int(bitmap.rows), int(bitmap.pitch)
        glyph = None
        if w and h:
            # FreeType reuses its glyph slot on the next load_glyph call.
            # Copy the bitmap now so later glyphs cannot overwrite it.
            glyph = Image.frombytes("L", (w, h), bytes(bitmap.buffer), "raw", "L", pitch, 1)
        gx, gy = pen_x + int(pos.x_offset), pen_y + int(pos.y_offset)
        left, top = gx + int(slot.bitmap_left) * 64, gy + int(slot.bitmap_top) * 64
        placements.append((left, top, glyph))
        min_x = min(min_x, left)
        max_x = max(max_x, left + w * 64)
        min_y = min(min_y, top - h * 64)
        max_y = max(max_y, top)
        pen_x += int(pos.x_advance)
        pen_y += int(pos.y_advance)
    pad_x = pad_y = 80
    width = max(1, (max(max_x, pen_x) - min(0, min_x) + 63) // 64 + pad_x * 2)
    height = max(1, (max_y - min_y + 63) // 64 + pad_y * 2)
    mask = Image.new("L", (width, height), 0)
    baseline = pad_y + (max_y + 63) // 64
    for left, top, glyph in placements:
        if glyph is None:
            continue
        x, y = pad_x + (left - min(0, min_x)) // 64, baseline - top // 64
        mask.paste(glyph, (x, y), glyph)
    bbox = mask.getbbox()
    if bbox:
        l, t, r, b = bbox
        mask = mask.crop((max(0, l-40), max(0, t-80), min(width, r+40), min(height, b+80)))
    return mask
