"""Glitch effects for pixel-art images."""

import random

from PIL import Image


def apply_glitch(image: Image.Image, strength: float = 0.5, slices: int = 8, seed=None) -> Image.Image:
    """Shift color channels and horizontal strips to create a glitch effect."""
    if strength < 0:
        raise ValueError("strength must be non-negative")
    if slices < 0:
        raise ValueError("slices must be non-negative")

    rng = random if seed is None else random.Random(seed)

    width, height = image.size
    red, green, blue = image.split()
    shift = int(6 * strength)
    red = red.transform(
        (width, height), Image.Transform.AFFINE, (1, 0, -shift, 0, 1, 0)
    )
    blue = blue.transform(
        (width, height), Image.Transform.AFFINE, (1, 0, shift, 0, 1, 0)
    )
    result = Image.merge("RGB", (red, green, blue))
    for _ in range(slices):
        y0 = rng.randrange(height)
        y1 = min(height, y0 + rng.randint(5, 30))
        dx = int(rng.randint(-30, 30) * strength)
        strip = result.crop((0, y0, width, y1))
        result.paste(strip, (dx, y0))
    return result