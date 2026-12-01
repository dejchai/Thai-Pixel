"""Relative-position checks for Thai combining marks using bundled Sarabun Bold."""
from pathlib import Path
import unicodedata

import freetype
import pytest

from thaipixel.shaping import render_mask_shaped, shape_text


FONT_PATH = str(
    (Path(__file__).resolve().parents[1] / "thaipixel" / "fonts" / "Sarabun-Bold.ttf").resolve()
)


def _glyph_bbox(text: str, character: str) -> tuple[float, float, float, float]:
    """Return a shaped glyph's left, top, right, bottom relative to its baseline."""
    face = freetype.Face(FONT_PATH)
    face.set_char_size(400 * 64)
    glyph_id = face.get_char_index(ord(character))
    glyph = next(
        (item for item in shape_text(text, FONT_PATH) if item["glyph_id"] == glyph_id),
        None,
    )
    assert glyph is not None, f"glyph for {character!r} missing from shaped text {text!r}"

    face.load_glyph(
        glyph["glyph_id"],
        freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_NORMAL,
    )
    slot = face.glyph
    left = glyph["x"] / 64 + slot.bitmap_left
    top = -(glyph["y"] / 64 + slot.bitmap_top)
    return left, top, left + slot.bitmap.width, top + slot.bitmap.rows


def test_upper_vowel_is_above_base_consonant():
    base = _glyph_bbox("กิ", "ก")
    mark = _glyph_bbox("กิ", "ิ")

    assert mark[1] < base[1], "สระบนอยู่ผิดตำแหน่ง: กิ"


def test_lower_vowel_is_below_base_consonant():
    base = _glyph_bbox("กุ", "ก")
    mark = _glyph_bbox("กุ", "ุ")

    assert mark[3] > base[3], "สระล่างอยู่ผิดตำแหน่ง: กุ"


@pytest.mark.parametrize("text, tone_mark", [("ก่", "่"), ("ก้", "้"), ("ก๊", "๊")])
def test_tone_mark_stays_above_and_within_base(text: str, tone_mark: str):
    base = _glyph_bbox(text, "ก")
    mark = _glyph_bbox(text, tone_mark)

    base_center = (base[0] + base[2]) / 2
    mark_center = (mark[0] + mark[2]) / 2

    assert base[0] <= mark_center <= base[2], f"วรรณยุกต์ไม่อยู่กึ่งกลางพยัญชนะ: {text}"
    assert mark[3] <= base[1], f"วรรณยุกต์หลุดจากพยัญชนะ: {text} (mark overlaps base vertically)"


def test_mixed_thai_text_has_mask_and_all_base_clusters():
    text = "สวัสดี"
    glyphs = shape_text(text, FONT_PATH)
    mask = render_mask_shaped(text, FONT_PATH)
    expected_cluster_starts = {
        index
        for index, character in enumerate(text)
        if not unicodedata.category(character).startswith("M")
    }
    actual_clusters = {glyph["cluster"] for glyph in glyphs}

    assert mask.getbbox() is not None, "ประโยคผสม สวัสดี ได้ mask ว่าง"
    assert glyphs, "ประโยคผสม สวัสดี ไม่คืน glyph"
    assert expected_cluster_starts <= actual_clusters, (
        f"ประโยคผสม สวัสดี มี cluster หาย: expected {expected_cluster_starts}, got {actual_clusters}"
    )