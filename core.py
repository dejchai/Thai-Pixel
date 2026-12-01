# thaipixel/core.py
from PIL import Image, ImageDraw, ImageFont

def render_thai(
    text: str,
    font_path: str = "Sarabun-Bold.ttf",
    font_size: int = 200,
    pixel_size: int = 8,          # ยิ่งเยอะ ยิ่งเหลี่ยมใหญ่
    color_top: tuple = (255, 230, 0),    # เหลือง
    color_bottom: tuple = (255, 0, 200), # ชมพู
    bg: tuple = (0, 0, 0),
    glitch: float = 0.0,          # 0.0 - 1.0
    glitch_slices: int = 8,
):
    # 1. render ข้อความไทยด้วยฟอนต์จริง
    font = ImageFont.truetype(font_path, font_size)
    tmp = Image.new("L", (10, 10))
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), text, font=font)
    w, h = bbox[2]-bbox[0], bbox[3]-bbox[1]

    img = Image.new("RGB", (w+40, h+40), bg)
    d = ImageDraw.Draw(img)
    d.text((20-bbox[0], 20-bbox[1]), text, font=font, fill=(255,255,255))

    # 2. ทำให้เป็นพิกเซลสี่เหลี่ยมล้วน
    small = img.resize(
        (img.width // pixel_size, img.height // pixel_size),
        Image.BOX
    )
    pixel = small.resize(img.size, Image.NEAREST)

    # 3. ใส่สีแยกบน-ล่างแบบในรูปตัวอย่าง
    out = Image.new("RGB", img.size, bg)
    px = pixel.load()
    op = out.load()
    for y in range(img.height):
        c = color_top if y < img.height // 2 else color_bottom
        for x in range(img.width):
            if px[x, y][0] > 128:
                op[x, y] = c

    # 4. glitch
    if glitch > 0:
        out = apply_glitch(out, glitch, glitch_slices)

    return out

def save(text, path="out.png", **kwargs):
    img = render_thai(text, **kwargs)
    img.save(path)
    return path