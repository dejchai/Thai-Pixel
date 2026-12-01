from PIL import Image
import pytest

from thaipixel.shaping import find_thai_font, has_raqm, render_mask_shaped, shape_text


def test_has_raqm_returns_bool():
    assert isinstance(has_raqm(), bool)


def test_find_thai_font_finds_available_font():
    assert find_thai_font().endswith((".ttf", ".ttc", ".otf"))


def test_shape_text_returns_glyph_ids_for_thai():
    glyphs = shape_text("โชคดีที่สุด", find_thai_font())
    assert glyphs
    assert all(isinstance(glyph["glyph_id"], int) for glyph in glyphs)


def test_render_mask_shaped_has_visible_pixels():
    mask = render_mask_shaped("โชคดีที่สุด", find_thai_font(), font_size=400)
    assert isinstance(mask, Image.Image)
    assert mask.getbbox() is not None
    assert sum(value > 0 for value in mask.get_flattened_data()) / (mask.width * mask.height) > 0.05


def test_render_mask_shaped_preserves_each_glyph_bitmap():
    font = find_thai_font()

    def ink_pixels(text):
        mask = render_mask_shaped(text, font, font_size=120)
        return sum(value > 0 for value in mask.get_flattened_data())

    combined_ink = ink_pixels("CE+")
    individual_ink = ink_pixels("C") + ink_pixels("E") + ink_pixels("+")

    assert combined_ink == individual_ink, (
        "Each shaped glyph must retain its own FreeType bitmap when later glyphs load"
    )


def test_fallback_is_used_when_raqm_is_false(monkeypatch):
    import thaipixel.core as core
    import thaipixel.shaping as shaping

    def fail_if_pillow_raqm_is_used(*args, **kwargs):
        pytest.fail("Pillow RAQM path was called while has_raqm() is False")

    monkeypatch.setattr(shaping, "has_raqm", lambda: False)
    monkeypatch.setattr(core, "_render_mask_pillow_raqm", fail_if_pillow_raqm_is_used)

    mask = core._render_mask("สวัสดี", find_thai_font())

    assert mask.getbbox() is not None
