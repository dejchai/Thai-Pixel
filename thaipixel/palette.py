"""Named color palettes used by image and terminal rendering."""

from typing import Dict, Optional, Tuple

RGBColor = Tuple[int, int, int]

PALETTES: Dict[str, Dict[str, RGBColor]] = {
    "neon-yellow-pink": {"top": (255, 230, 0), "bottom": (255, 0, 200)},
    "cyan-white": {"top": (0, 255, 255), "bottom": (255, 255, 255)},
    "green-purple": {"top": (0, 255, 120), "bottom": (180, 0, 255)},
    "mono-white": {"top": (255, 255, 255), "bottom": (255, 255, 255)},
    "unix-green": {"top": (120, 255, 120), "bottom": (0, 180, 60)},
    "amber-crt": {"top": (255, 220, 120), "bottom": (200, 90, 0)},
    "cga": {"top": (0, 255, 255), "bottom": (255, 0, 255)},
    "commodore": {"top": (128, 255, 255), "bottom": (0, 64, 192)},
    "gameboy": {"top": (202, 220, 159), "bottom": (15, 56, 15)},
    "ice-terminal": {"top": (190, 255, 255), "bottom": (40, 100, 255)},
}


def resolve_palette(
    palette: Optional[str] = None,
    color_top: Optional[RGBColor] = None,
    color_bottom: Optional[RGBColor] = None,
) -> Tuple[RGBColor, RGBColor]:
    """Resolve a named palette, with explicit colors taking precedence."""
    if color_top is not None or color_bottom is not None:
        return color_top or (255, 230, 0), color_bottom or (255, 0, 200)
    if palette is None:
        palette = "neon-yellow-pink"
    try:
        colors = PALETTES[palette]
    except KeyError as error:
        available = ", ".join(PALETTES)
        raise ValueError(f"unknown palette {palette!r}; choose from: {available}") from error
    return colors["top"], colors["bottom"]