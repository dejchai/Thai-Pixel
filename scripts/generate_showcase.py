"""Generate visual showcase PNGs and animated GIFs for Thai-Pixel docs."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from thaipixel import render_image, render_text
from thaipixel.banner import render_banner
from thaipixel.palette import PALETTES

ROOT = Path(__file__).resolve().parents[1]
DOCS_IMAGES = ROOT / "docs" / "images"
SAMPLES_DIR = DOCS_IMAGES / "samples"
FONTS_DIR = ROOT / "thaipixel" / "fonts"

# Ensure wide terminal width so showcase renders are never unexpectedly clamped
os.environ["COLUMNS"] = "240"

ANSI_RE = re.compile(r"\x1b\[([0-9;]*)m")

BG_DARK = (11, 16, 23)
CARD_BG = (17, 24, 34)
CARD_BORDER = (38, 52, 70)
TERM_BG = (13, 17, 23)
TEXT_PRIMARY = (240, 246, 252)
TEXT_MUTED = (139, 158, 179)
ACCENT_CYAN = (0, 235, 255)
ACCENT_GREEN = (100, 248, 197)
ACCENT_PINK = (255, 65, 195)
ACCENT_AMBER = (255, 200, 90)


def _load_font(candidates: List[str], size: int) -> ImageFont.FreeTypeFont:
    for path in candidates:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def ui_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    if bold:
        return _load_font(
            [
                r"C:\Windows\Fonts\tahomabd.ttf",
                r"C:\Windows\Fonts\LeelUIb.ttf",
                str(FONTS_DIR / "Sarabun-Bold.ttf"),
            ],
            size,
        )
    return _load_font(
        [
            r"C:\Windows\Fonts\tahoma.ttf",
            r"C:\Windows\Fonts\LeelawUI.ttf",
            str(FONTS_DIR / "NotoSansThai.ttf"),
            str(FONTS_DIR / "Sarabun-Bold.ttf"),
        ],
        size,
    )


def mono_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    if bold:
        return _load_font(
            [
                r"C:\Windows\Fonts\consolab.ttf",
                r"C:\Windows\Fonts\consola.ttf",
                str(FONTS_DIR / "Sarabun-Bold.ttf"),
            ],
            size,
        )
    return _load_font(
        [
            r"C:\Windows\Fonts\consola.ttf",
            str(FONTS_DIR / "Sarabun-Bold.ttf"),
        ],
        size,
    )


def draw_mixed_text(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int],
    text: str,
    size: int,
    fill: Tuple[int, int, int],
    bold: bool = False,
) -> None:
    """Draw monospace ASCII mixed with Thai glyphs without tofu boxes."""
    x, y = xy
    m_font = mono_font(size, bold=bold)
    t_font = ui_font(size, bold=bold)
    # Split into contiguous Thai vs non-Thai runs
    runs = re.findall(r"[\u0e00-\u0e7f]+|[^\u0e00-\u0e7f]+", text)
    for run in runs:
        is_thai = "\u0e00" <= run[0] <= "\u0e7f"
        fnt = t_font if is_thai else m_font
        y_adj = y - 2 if is_thai else y
        draw.text((x, y_adj), run, font=fnt, fill=fill)
        x += int(round(draw.textlength(run, font=fnt)))


def _parse_ansi_lines(rendered: str, default_fg: Tuple[int, int, int] = (225, 232, 240)):
    """Parse 24-bit ANSI foreground sequences into per-cell (char, rgb) rows."""
    rows = []
    current_color = default_fg
    for raw_line in rendered.splitlines():
        row = []
        pos = 0
        for match in ANSI_RE.finditer(raw_line):
            segment = raw_line[pos:match.start()]
            for ch in segment:
                row.append((ch, current_color))
            codes = match.group(1).split(";")
            if codes == ["0"] or codes == [""]:
                current_color = default_fg
            elif len(codes) == 5 and codes[0] == "38" and codes[1] == "2":
                current_color = (int(codes[2]), int(codes[3]), int(codes[4]))
            pos = match.end()
        for ch in raw_line[pos:]:
            row.append((ch, current_color))
        rows.append(row)
    return rows


def render_terminal_surface(
    rendered: str,
    cell_w: int = 8,
    cell_h: int = 16,
    bg: Tuple[int, int, int] = TERM_BG,
    default_fg: Tuple[int, int, int] = (226, 234, 242),
    pad: int = 16,
) -> Image.Image:
    """Render ANSI/text/banner output into a crisp pixel-accurate PIL image."""
    rows = _parse_ansi_lines(rendered, default_fg=default_fg)
    max_cols = max((len(r) for r in rows), default=1)
    num_rows = max(1, len(rows))
    width = max_cols * cell_w + pad * 2
    height = num_rows * cell_h + pad * 2
    img = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(img)

    # Use Thai-capable bold font for --cell-glyphs and Consolas for ASCII/box chars
    glyph_font_thai = _load_font([str(FONTS_DIR / "Sarabun-Bold.ttf")], max(10, int(cell_h * 0.88)))
    glyph_font_mono = mono_font(max(9, int(cell_h * 0.85)), bold=True)

    for r_idx, row in enumerate(rows):
        y0 = pad + r_idx * cell_h
        y_mid = y0 + cell_h // 2
        y1 = y0 + cell_h - 1
        for c_idx, (ch, color) in enumerate(row):
            if ch == " ":
                continue
            x0 = pad + c_idx * cell_w
            x1 = x0 + cell_w - 1
            if ch == "█":
                draw.rectangle((x0, y0, x1, y1), fill=color)
            elif ch == "▀":
                draw.rectangle((x0, y0, x1, y_mid - 1), fill=color)
            elif ch == "▄":
                draw.rectangle((x0, y_mid, x1, y1), fill=color)
            elif ch == "░":
                # Subtle dot-matrix shadow pattern matching terminal light shade
                for py in range(y0, y1 + 1, 2):
                    for px in range(x0 + (py // 2) % 2, x1 + 1, 2):
                        draw.point((px, py), fill=color)
            else:
                is_thai = "\u0e00" <= ch <= "\u0e7f"
                fnt = glyph_font_thai if is_thai else glyph_font_mono
                draw.text((x0, y0 - 1), ch, font=fnt, fill=color)
    return img


def fit_into_box(img: Image.Image, box_w: int, box_h: int, bg: Tuple[int, int, int] = (0, 0, 0)) -> Image.Image:
    """Scale img proportionally to fit inside (box_w, box_h) centered on bg."""
    canvas = Image.new("RGB", (box_w, box_h), bg)
    scale = min(box_w / max(1, img.width), box_h / max(1, img.height))
    nw = max(1, int(round(img.width * scale)))
    nh = max(1, int(round(img.height * scale)))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(resized, ((box_w - nw) // 2, (box_h - nh) // 2))
    return canvas


def draw_terminal_window(
    title: str,
    command: str,
    art_img: Image.Image,
    width: int,
    height: int,
    bg: Tuple[int, int, int] = TERM_BG,
) -> Image.Image:
    """Wrap rendered art inside a sleek terminal window card."""
    card = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle((0, 0, width - 1, height - 1), radius=14, fill=bg, outline=CARD_BORDER, width=2)
    # Header bar
    draw.rounded_rectangle((1, 1, width - 2, 38), radius=13, fill=(24, 32, 44))
    draw.rectangle((1, 24, width - 2, 39), fill=(24, 32, 44))
    draw.line((1, 39, width - 2, 39), fill=CARD_BORDER, width=1)
    for i, dot_col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = 20 + i * 18
        draw.ellipse((cx - 5, 14, cx + 5, 24), fill=dot_col)
    draw_mixed_text(draw, (82, 11), title, 14, TEXT_MUTED, bold=True)
    if command:
        draw_mixed_text(draw, (18, 49), f"$ {command}", 13, ACCENT_GREEN)
        art_top = 74
    else:
        art_top = 48
    art_box = fit_into_box(art_img, width - 28, height - art_top - 14, bg=bg)
    card.paste(art_box, (14, art_top))
    return card


def draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, bg, fg=(10, 14, 20), font_obj=None) -> int:
    f = font_obj or mono_font(13, bold=True)
    bbox = draw.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pw, ph = tw + 18, th + 10
    draw.rounded_rectangle((x, y, x + pw, y + ph), radius=7, fill=bg)
    draw.text((x + 9, y + 4), text, font=f, fill=fg)
    return x + pw + 10


# ------------------------------------------------------------------------------
# 1. Hero Animated Banner (docs/images/hero-banner.gif)
# ------------------------------------------------------------------------------
def build_hero_banner():
    W, H = 1200, 440
    slides = [
        (
            "image",
            "สวัสดี GitHub",
            None,
            "Sarabun-Bold · IMAGE 140 cols",
            140,
            "neon-yellow-pink",
            "cga",
            'thaipixel "สวัสดี GitHub" --mode image --pixel-cols 140 --palette neon-yellow-pink --shadow --shadow-palette cga',
        ),
        (
            "ansi",
            "คิดถึงเสมอ",
            "TorsilpKhitthuengSamoe.ttf",
            "Torsilp Khitthueng Samoe · ANSI 120 cols",
            120,
            "gameboy",
            "unix-green",
            'thaipixel "คิดถึงเสมอ" --mode ansi --font-path ".../TorsilpKhitthuengSamoe.ttf" --pixel-cols 120 --palette gameboy --shadow --shadow-palette unix-green',
        ),
        (
            "image",
            "อนาคตในอดีต",
            "FC Retrofit [Non-commercial].ttf",
            "FC Retrofit · IMAGE 120 cols",
            120,
            "ice-terminal",
            "commodore",
            'thaipixel "อนาคตในอดีต" --mode image --font-path ".../FC Retrofit [Non-commercial].ttf" --pixel-cols 120 --palette ice-terminal --shadow --shadow-palette commodore',
        ),
        (
            "image",
            "นักเก็ต",
            "MN Nugget.otf",
            "MN Nugget · IMAGE 130 cols",
            130,
            "amber-crt",
            "neon-yellow-pink",
            'thaipixel "นักเก็ต" --mode image --font-path ".../MN Nugget.otf" --pixel-cols 130 --palette amber-crt --shadow --shadow-palette neon-yellow-pink',
        ),
        (
            "ansi",
            "กรุงเทพ",
            "TorsilpThaiMai.ttf",
            "Torsilp ThaiMai · ANSI 120 cols",
            120,
            "cyan-white",
            "commodore",
            'thaipixel "กรุงเทพ" --mode ansi --font-path ".../TorsilpThaiMai.ttf" --pixel-cols 120 --palette cyan-white --shadow --shadow-palette commodore',
        ),
        (
            "ansi",
            "ลุยโลด",
            "2005_iannnnnSME.ttf",
            "2005_iannnnnSME · ANSI 120 cols",
            120,
            "unix-green",
            "cyan-white",
            'thaipixel "ลุยโลด" --mode ansi --font-path ".../2005_iannnnnSME.ttf" --pixel-cols 120 --palette unix-green --shadow --shadow-palette cyan-white',
        ),
    ]

    def make_hero_frame(mode, word, font_file, badge_label, cols, palette, shadow_pal, cmd):
        img = Image.new("RGB", (W, H), BG_DARK)
        draw = ImageDraw.Draw(img)
        # Subtle grid
        for gx in range(0, W, 40):
            draw.line((gx, 0, gx, H), fill=(17, 25, 36), width=1)
        for gy in range(0, H, 40):
            draw.line((0, gy, W, gy), fill=(17, 25, 36), width=1)
        draw.rounded_rectangle((16, 16, W - 16, H - 16), radius=18, outline=CARD_BORDER, width=2)

        # Header pills
        nx = draw_badge(draw, 36, 30, "THAI-PIXEL", ACCENT_GREEN)
        draw_badge(draw, nx, 30, "PNG · ANSI · TEXT · BANNER", (32, 46, 66), fg=TEXT_PRIMARY)

        font_badge_font = mono_font(13, bold=True)
        fb_w = int(round(draw.textlength(badge_label, font=font_badge_font))) + 24
        draw_badge(draw, W - fb_w - 36, 30, badge_label, (28, 40, 56), fg=ACCENT_CYAN, font_obj=font_badge_font)

        fp = str(FONTS_DIR / font_file) if font_file else None
        if mode == "image":
            art = render_image(
                word,
                font_path=fp,
                pixel_cols=cols,
                output_width=1100,
                palette=palette,
                bg=BG_DARK,
                shadow=True,
                shadow_palette=shadow_pal,
            )
        else:
            rendered = render_text(
                word,
                font_path=fp,
                pixel_cols=cols,
                palette=palette,
                use_color=True,
                shadow=True,
                shadow_palette=shadow_pal,
            )
            art = render_terminal_surface(rendered, cell_w=9, cell_h=18, bg=BG_DARK, pad=6)

        fitted = fit_into_box(art, W - 100, 260, bg=BG_DARK)
        img.paste(fitted, (50, 82))

        # Bottom command bar (auto-size font so long commands never clip)
        draw.rounded_rectangle((36, H - 70, W - 36, H - 28), radius=10, fill=(18, 25, 35), outline=CARD_BORDER, width=1)
        cmd_str = f"$ {cmd}"
        cmd_size = 14
        while cmd_size > 10:
            est_w = sum(
                draw.textlength(run, font=(ui_font(cmd_size) if "\u0e00" <= run[0] <= "\u0e7f" else mono_font(cmd_size)))
                for run in re.findall(r"[\u0e00-\u0e7f]+|[^\u0e00-\u0e7f]+", cmd_str)
            )
            if est_w <= W - 108:
                break
            cmd_size -= 1
        y_cmd = H - 49 - cmd_size // 2
        draw_mixed_text(draw, (54, y_cmd), cmd_str, cmd_size, ACCENT_GREEN)
        return img

    key_frames = [make_hero_frame(*slide) for slide in slides]
    frames = []
    durations = []
    for i, cur in enumerate(key_frames):
        nxt = key_frames[(i + 1) % len(key_frames)]
        frames.append(cur)
        durations.append(1850)
        for step in (0.25, 0.55, 0.82):
            frames.append(Image.blend(cur, nxt, step))
            durations.append(65)

    out_path = DOCS_IMAGES / "hero-banner.gif"
    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print("Saved", out_path)


# ------------------------------------------------------------------------------
# 2. Real-World Use-Case Mockup Slideshow (docs/images/usecase-showcase.gif)
# ------------------------------------------------------------------------------
def build_usecase_gif():
    W, H = 1200, 670
    frames = []
    durations = []

    def base_slide(tag: str, title: str, subtitle: str, tag_color):
        canvas = Image.new("RGB", (W, H), (8, 12, 18))
        draw = ImageDraw.Draw(canvas)
        for gx in range(0, W, 48):
            draw.line((gx, 0, gx, H), fill=(15, 22, 32), width=1)
        for gy in range(0, H, 48):
            draw.line((0, gy, W, gy), fill=(15, 22, 32), width=1)
        nx = draw_badge(draw, 38, 26, tag, tag_color)
        draw.text((nx + 6, 26), title, font=ui_font(26, bold=True), fill=TEXT_PRIMARY)
        draw.text((38, 66), subtitle, font=ui_font(17), fill=TEXT_MUTED)
        return canvas, draw

    # Slide 1: Unix / Zsh Terminal + Fastfetch
    s1, d1 = base_slide("USE CASE 01", "Unix / Linux Terminal MOTD & Fastfetch", "ทักทายทุกครั้งที่เปิด Terminal ด้วย ~/.bashrc หรือ ~/.zshrc ในโหมด ANSI 24-bit", ACCENT_GREEN)
    art1 = render_terminal_surface(
        render_text("ระบบพร้อม", mode="ansi" if False else "text", pixel_cols=78, palette="unix-green", use_color=True),
        cell_w=9, cell_h=17,
    ) if False else None
    art1 = render_terminal_surface(
        render_text("ระบบพร้อม", pixel_cols=78, palette="unix-green", use_color=True, shadow=True, shadow_palette="cyan-white"),
        cell_w=9, cell_h=17,
    )
    win1 = Image.new("RGB", (W - 76, 530), TERM_BG)
    wd1 = ImageDraw.Draw(win1)
    wd1.rounded_rectangle((0, 0, win1.width - 1, win1.height - 1), radius=14, fill=TERM_BG, outline=CARD_BORDER, width=2)
    wd1.rounded_rectangle((1, 1, win1.width - 2, 38), radius=13, fill=(24, 32, 44))
    wd1.rectangle((1, 24, win1.width - 2, 39), fill=(24, 32, 44))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        wd1.ellipse((16 + i * 18, 14, 26 + i * 18, 24), fill=c)
    wd1.text((82, 11), "zsh — crazyhorse@archlinux: ~", font=mono_font(14, bold=True), fill=TEXT_MUTED)
    draw_mixed_text(wd1, (24, 52), '$ thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow --shadow-palette cyan-white', 15, ACCENT_GREEN)
    win1.paste(fit_into_box(art1, 720, 290, bg=TERM_BG), (24, 86))
    # Right side fastfetch-style specs
    rx = 770
    wd1.line((rx - 20, 92, rx - 20, 380), fill=CARD_BORDER, width=2)
    specs = [
        ("crazyhorse@archlinux", ACCENT_GREEN),
        ("--------------------", TEXT_MUTED),
        ("OS: Arch Linux x86_64", TEXT_PRIMARY),
        ("Kernel: 6.12.1-arch1", TEXT_PRIMARY),
        ("Shell: zsh 5.9", TEXT_PRIMARY),
        ("Terminal: Windows Terminal", TEXT_PRIMARY),
        ("CPU: Ryzen 7 7800X3D", TEXT_PRIMARY),
        ("Memory: 11.4 / 32.0 GiB", TEXT_PRIMARY),
        ("MOTD: Thai-Pixel v0.1.0", ACCENT_CYAN),
    ]
    for idx_s, (line_txt, col) in enumerate(specs):
        wd1.text((rx, 100 + idx_s * 30), line_txt, font=mono_font(15, bold=(idx_s == 0)), fill=col)
    wd1.text((24, 468), "crazyhorse@archlinux ~> _", font=mono_font(17, bold=True), fill=ACCENT_CYAN)
    s1.paste(win1, (38, 106))
    frames.append(s1); durations.append(2400)

    # Slide 2: Router / Server SSH Login Banner
    s2, d2 = base_slide("USE CASE 02", "Router, Switch & Server SSH Banner (/etc/motd)", "แยกแยะเครื่อง Production / Core Router ได้ทันทีตอน SSH เข้าเครื่อง ลดโอกาสสั่งผิดเครื่อง", ACCENT_AMBER)
    win2 = Image.new("RGB", (W - 76, 530), (16, 12, 10))
    wd2 = ImageDraw.Draw(win2)
    wd2.rounded_rectangle((0, 0, win2.width - 1, win2.height - 1), radius=14, fill=(16, 12, 10), outline=(92, 62, 28), width=2)
    wd2.rounded_rectangle((1, 1, win2.width - 2, 38), radius=13, fill=(32, 24, 16))
    wd2.rectangle((1, 24, win2.width - 2, 39), fill=(32, 24, 16))
    wd2.text((20, 11), "SSH — admin@router-bkk-01.corp.internal (Port 22)", font=mono_font(14, bold=True), fill=ACCENT_AMBER)
    banner_txt = render_banner("ROUTER-BKK-01", font="ansi_shadow", width=95)
    banner_img = render_terminal_surface(banner_txt, cell_w=9, cell_h=17, bg=(16, 12, 10), default_fg=(255, 195, 95), pad=6)
    win2.paste(fit_into_box(banner_img, 1040, 125, bg=(16, 12, 10)), (26, 48))
    srv_ansi = render_text("เซิร์ฟเวอร์-01", pixel_cols=90, palette="amber-crt", use_color=True, shadow=True, shadow_palette="mono-white")
    srv_img = render_terminal_surface(srv_ansi, cell_w=8, cell_h=15, bg=(16, 12, 10), pad=6)
    win2.paste(fit_into_box(srv_img, 1040, 230, bg=(16, 12, 10)), (26, 182))
    wd2.rounded_rectangle((28, 424, win2.width - 28, 506), radius=8, fill=(32, 20, 14), outline=(140, 75, 25), width=1)
    wd2.text((44, 436), "WARNING: Authorized administrators only. All sessions are logged.", font=mono_font(15, bold=True), fill=(255, 130, 80))
    wd2.text((44, 466), "Last login: Tue Dec 02 13:20:11 2026 | BGP Peers: 4/4 UP | Load: 0.14 0.18 0.15", font=mono_font(14), fill=TEXT_PRIMARY)
    s2.paste(win2, (38, 106))
    frames.append(s2); durations.append(2400)

    # Slide 3: Raspberry Pi Homelab
    s3, d3 = base_slide("USE CASE 03", "Raspberry Pi & Homelab Dashboard MOTD", "แต่งหน้าจอบอร์ดเล็กอย่าง Raspberry Pi / Pi-hole / Home Assistant ให้มีเอกลักษณ์ภาษาไทย", (150, 220, 110))
    win3 = Image.new("RGB", (W - 76, 530), (14, 22, 14))
    wd3 = ImageDraw.Draw(win3)
    wd3.rounded_rectangle((0, 0, win3.width - 1, win3.height - 1), radius=14, fill=(14, 22, 14), outline=(55, 95, 55), width=2)
    wd3.rounded_rectangle((1, 1, win3.width - 2, 38), radius=13, fill=(24, 40, 24))
    wd3.rectangle((1, 24, win3.width - 2, 39), fill=(24, 40, 24))
    wd3.text((20, 11), "ssh pi@raspberrypi5.local — Homelab Node", font=mono_font(14, bold=True), fill=(180, 230, 150))
    pi_ansi = render_text("พายน้อย v5", pixel_cols=85, palette="gameboy", use_color=True, shadow=True, shadow_palette="unix-green")
    pi_img = render_terminal_surface(pi_ansi, cell_w=9, cell_h=17, bg=(14, 22, 14), pad=8)
    win3.paste(fit_into_box(pi_img, 1040, 290, bg=(14, 22, 14)), (26, 56))
    wd3.rounded_rectangle((28, 368, win3.width - 28, 504), radius=10, fill=(20, 34, 20), outline=(65, 115, 65), width=1)
    wd3.text((46, 386), "Model     : Raspberry Pi 5 Model B Rev 1.0 (8GB)      CPU Temp : 44.2 C", font=mono_font(15), fill=(202, 220, 159))
    wd3.text((46, 420), "Services  : Docker (12 up) · Pi-hole (28.4% blocked) · WireGuard VPN", font=mono_font(15), fill=ACCENT_GREEN)
    draw_mixed_text(wd3, (46, 454), '$ thaipixel "พายน้อย v5" --mode ansi --palette gameboy --shadow --shadow-palette unix-green', 14, TEXT_MUTED)
    s3.paste(win3, (38, 106))
    frames.append(s3); durations.append(2400)

    # Slide 4: Discord Server Welcome & Channel Art
    s4, d4 = base_slide("USE CASE 04", "Discord Server Welcome Banner & Bot Art", "สร้างรูปต้อนรับสมาชิกใหม่ใน Discord หรือข้อความบล็อกภาษาไทยสำหรับประกาศประจำห้อง", (88, 101, 242))
    win4 = Image.new("RGB", (W - 76, 530), (49, 51, 56))
    wd4 = ImageDraw.Draw(win4)
    wd4.rounded_rectangle((0, 0, win4.width - 1, win4.height - 1), radius=14, fill=(49, 51, 56), outline=(72, 76, 86), width=2)
    # Sidebar
    wd4.rounded_rectangle((1, 1, 230, win4.height - 2), radius=14, fill=(43, 45, 49))
    wd4.rectangle((210, 1, 230, win4.height - 2), fill=(43, 45, 49))
    wd4.text((22, 22), "THAI DEV CLUB", font=ui_font(17, bold=True), fill=TEXT_PRIMARY)
    channels = ["# welcome", "# ประกาศข่าว", "# ห้องนั่งเล่น", "# dev-showcase", "# bot-commands"]
    for i, ch in enumerate(channels):
        bg_ch = (64, 66, 73) if i == 0 else (43, 45, 49)
        wd4.rounded_rectangle((12, 66 + i * 42, 218, 100 + i * 42), radius=6, fill=bg_ch)
        wd4.text((22, 72 + i * 42), ch, font=ui_font(15, bold=(i == 0)), fill=TEXT_PRIMARY if i == 0 else TEXT_MUTED)
    # Main chat area
    wd4.text((260, 22), "# welcome", font=ui_font(19, bold=True), fill=TEXT_PRIMARY)
    wd4.line((231, 58, win4.width - 2, 58), fill=(35, 37, 42), width=2)
    # Bot message + embed
    wd4.ellipse((260, 82, 304, 126), fill=(88, 101, 242))
    wd4.text((271, 93), "TP", font=mono_font(16, bold=True), fill=TEXT_PRIMARY)
    wd4.text((318, 82), "ThaiPixel Bot", font=ui_font(16, bold=True), fill=(130, 145, 255))
    draw_badge(wd4, 434, 80, "APP", (88, 101, 242), fg=TEXT_PRIMARY, font_obj=mono_font(11, bold=True))
    wd4.text((318, 108), "Welcome @NewMember! ส่งการ์ดต้อนรับอัตโนมัติจาก Thai-Pixel API", font=ui_font(14), fill=(219, 222, 225))
    # Discord embed card
    wd4.rounded_rectangle((318, 142, win4.width - 34, 502), radius=8, fill=(35, 37, 42))
    wd4.rectangle((318, 142, 324, 502), fill=ACCENT_CYAN)
    disc_img = render_image("ยินดีต้อนรับสู่ Discord", pixel_cols=140, output_width=760, palette="cyan-white", shadow=True, bg=(12, 16, 22))
    win4.paste(fit_into_box(disc_img, 740, 210, bg=(12, 16, 22)), (342, 162))
    wd4.text((342, 392), "Command used:", font=ui_font(13, bold=True), fill=TEXT_MUTED)
    draw_mixed_text(wd4, (342, 416), 'thaipixel "ยินดีต้อนรับสู่ Discord" --mode image --palette cyan-white --shadow', 13, ACCENT_GREEN)
    wd4.text((342, 452), "Tip: Use --mode text --pixel-cols 60 for inline monospace code blocks!", font=ui_font(13), fill=(180, 190, 205))
    s4.paste(win4, (38, 106))
    frames.append(s4); durations.append(2400)

    # Slide 5: Influencer / Streamer / GitHub Profile
    s5, d5 = base_slide("USE CASE 05", "Influencer, Streamer & GitHub Profile Banners", "ทำปก GitHub Profile README, ป้าย OBS สตรีมสด, ปก YouTube หรือภาพสไตล์ Cyber Retro", ACCENT_PINK)
    win5 = Image.new("RGB", (W - 76, 530), (13, 17, 23))
    wd5 = ImageDraw.Draw(win5)
    wd5.rounded_rectangle((0, 0, win5.width - 1, win5.height - 1), radius=14, fill=(13, 17, 23), outline=CARD_BORDER, width=2)
    wd5.rounded_rectangle((1, 1, win5.width - 2, 38), radius=13, fill=(22, 27, 34))
    wd5.rectangle((1, 24, win5.width - 2, 39), fill=(22, 27, 34))
    wd5.text((22, 11), "github.com/creator-th  ·  README.md / Stream Overlay Preview", font=mono_font(14, bold=True), fill=TEXT_MUTED)
    stream_img = render_image("สตรีมสด", pixel_cols=110, output_width=640, palette="neon-yellow-pink", glitch=0.35, seed=7, shadow=True, shadow_palette="cga", bg=(13, 17, 23))
    pae_img = render_image("แพ้ = CE+", pixel_cols=100, output_width=460, palette="cyan-white", shadow=True, bg=(13, 17, 23))
    win5.paste(fit_into_box(stream_img, 540, 260, bg=(13, 17, 23)), (32, 62))
    win5.paste(fit_into_box(pae_img, 500, 260, bg=(13, 17, 23)), (596, 62))
    wd5.line((32, 344, win5.width - 32, 344), fill=CARD_BORDER, width=1)
    wd5.text((34, 366), "Hi there! I build retro tools, Thai CLI art & game overlays.", font=ui_font(20, bold=True), fill=TEXT_PRIMARY)
    wd5.text((34, 404), "1) GitHub Profile Hero GIF / PNG   2) OBS 'Starting Soon / Live' Overlay   3) Social Cover", font=ui_font(15), fill=TEXT_MUTED)
    wd5.rounded_rectangle((34, 444, win5.width - 34, 496), radius=8, fill=(22, 27, 34), outline=CARD_BORDER, width=1)
    draw_mixed_text(wd5, (52, 461), '$ thaipixel "สตรีมสด" --mode image --palette neon-yellow-pink --glitch 0.35 --seed 7 --shadow --shadow-palette cga', 14, ACCENT_GREEN)
    s5.paste(win5, (38, 106))
    frames.append(s5); durations.append(2400)

    # Slide 6: CLI Splash & Indie Game Title
    s6, d6 = base_slide("USE CASE 06", "Python CLI Splash Screens & Indie Game Title Art", "ฝัง Thai-Pixel ในแอป Python หรือทำหน้าจอไตเติลเกมแนว 8-bit / Cyber Glitch ด้วย API 2 บรรทัด", ACCENT_CYAN)
    win6 = Image.new("RGB", (W - 76, 530), BG_DARK)
    wd6 = ImageDraw.Draw(win6)
    wd6.rounded_rectangle((0, 0, win6.width - 1, win6.height - 1), radius=14, fill=BG_DARK, outline=CARD_BORDER, width=2)
    game_img = render_image("เกมโอเวอร์", pixel_cols=110, output_width=560, palette="neon-yellow-pink", glitch=0.55, seed=42, bg=BG_DARK)
    splash_ansi = render_text("พร้อมลุย", pixel_cols=76, palette="cyan-white", use_color=True, glitch_text="full", seed=9)
    splash_img = render_terminal_surface(splash_ansi, cell_w=7, cell_h=14, bg=(16, 22, 30), pad=10)
    win6.paste(fit_into_box(game_img, 510, 270, bg=BG_DARK), (26, 30))
    win6.paste(fit_into_box(splash_img, 530, 270, bg=(16, 22, 30)), (566, 30))
    wd6.rounded_rectangle((26, 326, win6.width - 26, 502), radius=10, fill=(17, 24, 34), outline=CARD_BORDER, width=1)
    code_lines = [
        ("from thaipixel import render_image, render_thai", ACCENT_CYAN),
        ('img = render_image("เกมโอเวอร์", palette="neon-yellow-pink", glitch=0.55, seed=42)', TEXT_PRIMARY),
        ('print(render_thai("พร้อมลุย", mode="ansi", palette="cyan-white", glitch_text="full", seed=9))', ACCENT_GREEN),
    ]
    for ci, (cline, ccol) in enumerate(code_lines):
        draw_mixed_text(wd6, (44, 352 + ci * 46), cline, 15, ccol)
    s6.paste(win6, (38, 106))
    frames.append(s6); durations.append(2400)

    out_path = DOCS_IMAGES / "usecase-showcase.gif"
    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print("Saved", out_path)


# ------------------------------------------------------------------------------
# 3. Glitch Animation Demo (docs/images/glitch-demo.gif)
# ------------------------------------------------------------------------------
def build_glitch_gif():
    W, H = 960, 340
    frames = []
    durations = []
    steps = [
        (0.0, 1, "off"),
        (0.15, 2, "rgb"),
        (0.35, 7, "full"),
        (0.60, 13, "full"),
        (0.35, 19, "rgb"),
        (0.10, 25, "off"),
    ]
    for strength, seed, gtext in steps:
        canvas = Image.new("RGB", (W, H), BG_DARK)
        draw = ImageDraw.Draw(canvas)
        draw.rounded_rectangle((8, 8, W - 8, H - 8), radius=14, outline=CARD_BORDER, width=2)
        draw.text((24, 18), f"IMAGE GLITCH: --glitch {strength:.2f} --seed {seed}", font=mono_font(14, bold=True), fill=ACCENT_PINK)
        draw.text((W // 2 + 16, 18), f"ANSI GLITCH: --glitch-text {gtext}", font=mono_font(14, bold=True), fill=ACCENT_CYAN)

        left_img = render_image("เกมโอเวอร์", pixel_cols=100, output_width=440, palette="neon-yellow-pink", glitch=strength, seed=seed, bg=BG_DARK)
        canvas.paste(fit_into_box(left_img, 440, 250, bg=BG_DARK), (22, 56))

        right_ansi = render_text("พร้อมลุย", pixel_cols=70, palette="cyan-white", use_color=True, glitch_text=gtext, seed=seed)
        right_img = render_terminal_surface(right_ansi, cell_w=6, cell_h=12, bg=TERM_BG, pad=10)
        canvas.paste(fit_into_box(right_img, 440, 250, bg=TERM_BG), (W // 2 + 16, 56))

        frames.append(canvas)
        durations.append(450 if strength in (0.0, 0.60) else 240)

    out_path = DOCS_IMAGES / "glitch-demo.gif"
    frames[0].save(out_path, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)
    print("Saved", out_path)


# ------------------------------------------------------------------------------
# 4. Modes Comparison (docs/images/modes-comparison.png)
# ------------------------------------------------------------------------------
def build_modes_comparison():
    W, H = 1280, 680
    canvas = Image.new("RGB", (W, H), BG_DARK)
    draw = ImageDraw.Draw(canvas)
    draw.text((32, 20), "Thai-Pixel Output Modes (--mode)", font=ui_font(26, bold=True), fill=TEXT_PRIMARY)
    draw.text((32, 54), "Four rendering modes from one CLI: PNG images, 24-bit ANSI terminals, plain UTF-8 blocks, and FIGlet banners.", font=ui_font(15), fill=TEXT_MUTED)

    img_out = render_image("สวัสดี", pixel_cols=110, output_width=560, palette="cyan-white", shadow=True, bg=BG_DARK)
    ansi_out = render_terminal_surface(render_text("สวัสดี", pixel_cols=76, palette="unix-green", use_color=True), cell_w=7, cell_h=14)
    text_out = render_terminal_surface(render_text("สวัสดี", pixel_cols=76, use_color=False), cell_w=7, cell_h=14, default_fg=(225, 232, 240))
    ban_out = render_terminal_surface(render_banner("THAI PIXEL", font="ansi_shadow", width=90), cell_w=7, cell_h=14, default_fg=ACCENT_AMBER)

    panels = [
        ("1. --mode image (PNG + Shadow)", 'thaipixel "สวัสดี" --mode image --palette cyan-white --shadow', img_out, BG_DARK),
        ("2. --mode ansi (24-bit Terminal Color)", 'thaipixel "สวัสดี" --mode ansi --palette unix-green', ansi_out, TERM_BG),
        ("3. --mode text (Plain UTF-8 Blocks)", 'thaipixel "สวัสดี" --mode text --pixel-cols 76', text_out, TERM_BG),
        ("4. --mode banner (FIGlet ASCII Header)", 'thaipixel "THAI PIXEL" --mode banner --banner-font ansi_shadow', ban_out, TERM_BG),
    ]
    cw, ch = 595, 275
    positions = [(32, 96), (653, 96), (32, 388), (653, 388)]
    for (title, cmd, content, bg), (px, py) in zip(panels, positions):
        card = draw_terminal_window(title, cmd, content, cw, ch, bg=bg)
        canvas.paste(card, (px, py))

    out_path = DOCS_IMAGES / "modes-comparison.png"
    canvas.save(out_path)
    print("Saved", out_path)


# ------------------------------------------------------------------------------
# 5. Pixel-Cols Resolution Scale (docs/images/pixel-cols-scale.png)
# ------------------------------------------------------------------------------
def build_pixel_cols_scale():
    cols_list = [20, 30, 40, 80, 120]
    W = 1200
    row_h = 155
    H = 95 + len(cols_list) * row_h
    canvas = Image.new("RGB", (W, H), BG_DARK)
    draw = ImageDraw.Draw(canvas)
    draw.text((32, 20), "Resolution Scaling (--pixel-cols)", font=ui_font(25, bold=True), fill=TEXT_PRIMARY)
    draw.text((32, 52), 'Comparing thaipixel "สวัสดี" --mode text across 20, 30, 40, 80, and 120 columns.', font=ui_font(15), fill=TEXT_MUTED)

    for idx, pcols in enumerate(cols_list):
        y = 88 + idx * row_h
        draw.rounded_rectangle((32, y, W - 32, y + row_h - 14), radius=12, fill=TERM_BG, outline=CARD_BORDER, width=1)
        draw.text((48, y + 14), f"--pixel-cols {pcols}", font=mono_font(16, bold=True), fill=ACCENT_GREEN)
        draw_mixed_text(draw, (48, y + 40), f'thaipixel "สวัสดี" --mode text --pixel-cols {pcols}', 14, TEXT_MUTED)
        art = render_terminal_surface(render_text("สวัสดี", pixel_cols=pcols, use_color=False), cell_w=6, cell_h=12, pad=8)
        canvas.paste(fit_into_box(art, 620, row_h - 26, bg=TERM_BG), (520, y + 6))

    out_path = DOCS_IMAGES / "pixel-cols-scale.png"
    canvas.save(out_path)
    print("Saved", out_path)


# ------------------------------------------------------------------------------
# 6. All 10 Palettes Rendered (docs/images/palettes-rendered.png)
# ------------------------------------------------------------------------------
def build_palettes_rendered():
    names = list(PALETTES.keys())
    W, H = 1280, 740
    canvas = Image.new("RGB", (W, H), BG_DARK)
    draw = ImageDraw.Draw(canvas)
    draw.text((32, 20), "All 10 Built-in Palettes Rendered (--palette)", font=ui_font(25, bold=True), fill=TEXT_PRIMARY)
    draw.text((32, 52), 'Real Thai text output across all palettes in thaipixel/palette.py ("สวัสดี").', font=ui_font(15), fill=TEXT_MUTED)

    cw, ch = 595, 118
    for idx, pname in enumerate(names):
        col = idx % 2
        row = idx // 2
        x = 32 + col * (cw + 26)
        y = 92 + row * (ch + 12)
        draw.rounded_rectangle((x, y, x + cw, y + ch), radius=12, fill=CARD_BG, outline=CARD_BORDER, width=1)
        top_c, bot_c = PALETTES[pname]["top"], PALETTES[pname]["bottom"]
        draw.rounded_rectangle((x + 14, y + 16, x + 36, y + 38), radius=4, fill=top_c)
        draw.rounded_rectangle((x + 42, y + 16, x + 64, y + 38), radius=4, fill=bot_c)
        draw.text((x + 76, y + 17), pname, font=mono_font(16, bold=True), fill=TEXT_PRIMARY)
        draw.text((x + 14, y + 54), f"--palette {pname}", font=mono_font(13), fill=TEXT_MUTED)
        art = render_image("สวัสดี", pixel_cols=90, output_width=400, palette=pname, bg=CARD_BG)
        canvas.paste(fit_into_box(art, 250, 96, bg=CARD_BG), (x + 330, y + 11))

    out_path = DOCS_IMAGES / "palettes-rendered.png"
    canvas.save(out_path)
    print("Saved", out_path)


# ------------------------------------------------------------------------------
# 7. Effects & Options Showcase (docs/images/effects-showcase.png)
# ------------------------------------------------------------------------------
def build_effects_showcase():
    W, H = 1280, 720
    canvas = Image.new("RGB", (W, H), BG_DARK)
    draw = ImageDraw.Draw(canvas)
    draw.text((32, 20), "Effects, Shadows & Cell Glyphs", font=ui_font(25, bold=True), fill=TEXT_PRIMARY)
    draw.text((32, 52), "Glitch shaders, dual-palette drop shadows, custom cell glyphs, and terminal safety modes.", font=ui_font(15), fill=TEXT_MUTED)

    p1 = render_image("เกมโอเวอร์", pixel_cols=115, output_width=560, palette="neon-yellow-pink", glitch=0.38, seed=42, bg=BG_DARK)
    p2 = render_terminal_surface(render_text("พร้อมลุย", pixel_cols=76, palette="cyan-white", use_color=True, glitch_text="full", seed=9), cell_w=7, cell_h=14)
    p3 = render_image("สายลับ 007", pixel_cols=110, output_width=560, palette="ice-terminal", shadow=True, shadow_palette="green-purple", bg=BG_DARK)
    p4 = render_terminal_surface(
        render_text("ผัดไทย", font_path=str(FONTS_DIR / "padthaiDemo.ttf"), pixel_cols=80, palette="gameboy", cell_glyphs="ผดไทย", allow_combining_glyphs=True, shadow=True, shadow_palette="neon-yellow-pink"),
        cell_w=10, cell_h=18,
    )
    p5 = render_image("อิฐ", font_path=str(FONTS_DIR / "SOV_it.ttf"), pixel_cols=120, output_width=560, palette="amber-crt", cell_glyphs="ทดสอบ", bg=BG_DARK)
    p6 = render_terminal_surface(render_text("กรุงเทพ", font_path=str(FONTS_DIR / "TorsilpThaiMai.ttf"), pixel_cols=82, cell_glyphs="กทม", use_color=False), cell_w=10, cell_h=18)

    cards = [
        ("Image Glitch + Seed", "--mode image --glitch 0.38 --seed 42", p1, BG_DARK),
        ("Terminal Glitch (full)", "--mode ansi --glitch-text full --seed 9", p2, TERM_BG),
        ("Image Drop Shadow + Shadow Palette", "--shadow --shadow-palette green-purple", p3, BG_DARK),
        ("ANSI Shadow + Thai Cell Glyphs", '--cell-glyphs "ผดไทย" --shadow --shadow-palette neon-yellow-pink', p4, TERM_BG),
        ("Image Texture via --cell-glyphs", '--mode image --cell-glyphs "ทดสอบ" --palette amber-crt', p5, BG_DARK),
        ("Plain Text Custom Cell Glyphs", '--mode text --cell-glyphs "กทม"', p6, TERM_BG),
    ]
    cw, ch = 595, 195
    for i, (title, cmd, img, bg) in enumerate(cards):
        px = 32 + (i % 2) * (cw + 26)
        py = 92 + (i // 2) * (ch + 16)
        canvas.paste(draw_terminal_window(title, cmd, img, cw, ch, bg=bg), (px, py))

    out_path = DOCS_IMAGES / "effects-showcase.png"
    canvas.save(out_path)
    print("Saved", out_path)


# ------------------------------------------------------------------------------
# 8. Complete 13-Font Showcase Gallery (docs/images/fonts-gallery.png)
# ------------------------------------------------------------------------------
def build_fonts_gallery():
    font_items = [
        ("Sarabun Bold (Default · Bundled)", "SIL OFL 1.1 · Cadson Demak", "สวัสดี", "unix-green", None, "--font sarabun-bold", None),
        ("Noto Sans Thai (Bundled)", "SIL OFL 1.1 · Google Noto", "นาโต้", "cyan-white", None, "--font noto-sans-thai", None),
        ("SM Pixxa", "Free for Education · Saa3", "รักแล้วเด้อ", "commodore", "SM pixxa.ttf", '--font-path ".../SM pixxa.ttf"', None),
        ("FC Retrofit", "Free Non-Commercial · Fontcraft", "อนาคตในอดีต", "ice-terminal", "FC Retrofit [Non-commercial].ttf", '--font-path ".../FC Retrofit [Non-commercial].ttf"', None),
        ("Torsilp ThaiMai", "Free (Personal/Comm) · Torsilp", "กรุงเทพ", "amber-crt", "TorsilpThaiMai.ttf", '--font-path ".../TorsilpThaiMai.ttf"', None),
        ("Torsilp Khitthueng Samoe", "Free (Personal/Comm) · Torsilp", "คิดถึงเสมอ", "neon-yellow-pink", "TorsilpKhitthuengSamoe.ttf", '--font-path ".../TorsilpKhitthuengSamoe.ttf"', None),
        ("SOV_Maimee", "SIL OFL · uvSOV", "ไม่มี", "cga", "SOV_Maimee.ttf", '--font-path ".../SOV_Maimee.ttf"', None),
        ("SOV_it", "SIL OFL · uvSOV", "อิฐ", "mono-white", "SOV_it.ttf", '--font-path ".../SOV_it.ttf" --cell-glyphs "ทดสอบ"', "ทดสอบ"),
        ("LMF Padthai (Demo)", "Free Personal Demo · First", "ผัดไทย", "ice-terminal", "padthaiDemo.ttf", '--font-path ".../padthaiDemo.ttf"', None),
        ("MN Nugget", "Free Personal · MANEE MEEFONT", "นักเก็ต", "green-purple", "MN Nugget.otf", '--font-path ".../MN Nugget.otf"', None),
        ("MN Nugget Italic", "Free Personal · MANEE MEEFONT", "นักเก็ตเอียง", "commodore", "MN Nugget Italic.otf", '--font-path ".../MN Nugget Italic.otf"', None),
        ("2005_iannnnnCPU", "Free (f0nt.com) · iannnnn", "ซีพียู", "unix-green", "2005_iannnnnCPU.ttf", '--font-path ".../2005_iannnnnCPU.ttf"', None),
        ("2005_iannnnnSME", "Free (f0nt.com) · iannnnn", "ลุยโลด", "cyan-white", "2005_iannnnnSME.ttf", '--font-path ".../2005_iannnnnSME.ttf"', None),
    ]

    cols = 2
    rows = (len(font_items) + 1) // 2
    W = 1280
    cw, ch = 595, 152
    H = 104 + rows * (ch + 14)
    canvas = Image.new("RGB", (W, H), BG_DARK)
    draw = ImageDraw.Draw(canvas)
    draw.text((32, 20), "Thai-Pixel Font Gallery (All 13 Tested Fonts)", font=ui_font(26, bold=True), fill=TEXT_PRIMARY)
    draw.text((32, 54), "2 bundled OFL fonts (--font) + 11 community/designer fonts (--font-path). See README for creator download links.", font=ui_font(15), fill=TEXT_MUTED)

    for idx, (label, meta, phrase, pal, fname, cli_flag, cglyphs) in enumerate(font_items):
        r = idx // cols
        c = idx % cols
        # Center the 13th card across bottom or left-aligned nicely
        if idx == len(font_items) - 1 and len(font_items) % 2 == 1:
            x = (W - cw) // 2
        else:
            x = 32 + c * (cw + 26)
        y = 94 + r * (ch + 14)
        draw.rounded_rectangle((x, y, x + cw, y + ch), radius=12, fill=CARD_BG, outline=CARD_BORDER, width=1)
        draw.text((x + 16, y + 14), label, font=ui_font(17, bold=True), fill=TEXT_PRIMARY)
        draw.text((x + 16, y + 40), meta, font=ui_font(13), fill=ACCENT_CYAN)
        draw.text((x + 16, y + 64), f'"{phrase}"', font=ui_font(15, bold=True), fill=TEXT_MUTED)
        draw_mixed_text(draw, (x + 16, y + 120), cli_flag, 12, ACCENT_GREEN)

        if fname is None:
            font_key = "sarabun-bold" if "Sarabun" in label else "noto-sans-thai"
            art = render_image(phrase, font_name=font_key, pixel_cols=100, output_width=500, palette=pal, bg=CARD_BG, cell_glyphs=cglyphs)
        else:
            art = render_image(phrase, font_path=str(FONTS_DIR / fname), pixel_cols=110, output_width=500, palette=pal, bg=CARD_BG, cell_glyphs=cglyphs)
        canvas.paste(fit_into_box(art, 260, 102, bg=CARD_BG), (x + 320, y + 12))

    out_path = DOCS_IMAGES / "fonts-gallery.png"
    canvas.save(out_path)
    print("Saved", out_path)


def build_fonts_terminal_gallery():
    """Render terminal-mode font outputs from test.txt as crisp terminal cards."""
    items = [
        ("SM pixxa (--mode text)", "รักแล้วเด้อ", "SM pixxa.ttf", None, False, None, False, None, 90),
        ("FC Retrofit (--mode text)", "อนาคตในอดีต", "FC Retrofit [Non-commercial].ttf", None, False, None, False, None, 110),
        ("TorsilpThaiMai (--cell-glyphs กทม)", "กรุงเทพ", "TorsilpThaiMai.ttf", None, False, "กทม", False, None, 95),
        ("SOV_Maimee (--cell-glyphs ๑๒๓...)", "ไม่มี", "SOV_Maimee.ttf", None, False, "๑๒๓๔๕๖๗๘๙", False, None, 95),
        ("padthaiDemo (--mode ansi + shadow)", "ผัดไทย", "padthaiDemo.ttf", "gameboy", True, "ผดไทย", True, "neon-yellow-pink", 95),
        ("MN Nugget (--mode ansi + amber-crt)", "นักเก็ต", "MN Nugget.otf", "amber-crt", True, "นกเกต", False, None, 105),
        ("MN Nugget Italic (--mode ansi)", "นักเก็ตเอียง", "MN Nugget Italic.otf", "neon-yellow-pink", True, None, False, None, 105),
        ("2005_iannnnnCPU (--cell-glyphs cpu)", "ซีพียู", "2005_iannnnnCPU.ttf", "gameboy", True, "cpu", True, "neon-yellow-pink", 80),
        ("2005_iannnnnSME (--cell-glyphs ๑)", "ลุยโลด", "2005_iannnnnSME.ttf", "gameboy", True, "๑", True, "unix-green", 80),
        ("TorsilpKhitthuengSamoe (--shadow)", "คิดถึงเสมอ", "TorsilpKhitthuengSamoe.ttf", "gameboy", True, None, True, "unix-green", 90),
    ]
    W = 1280
    cw, ch = 595, 195
    rows = (len(items) + 1) // 2
    H = 98 + rows * (ch + 14)
    canvas = Image.new("RGB", (W, H), BG_DARK)
    draw = ImageDraw.Draw(canvas)
    draw.text((32, 20), "Terminal & Cell-Glyph Font Renders (ANSI / Text Modes)", font=ui_font(25, bold=True), fill=TEXT_PRIMARY)
    draw.text((32, 52), "Captured directly from test.txt terminal commands with true 24-bit ANSI colors, shadows, and Thai cell glyphs.", font=ui_font(15), fill=TEXT_MUTED)

    for idx, (title, phrase, fname, pal, use_col, glyphs, sh, sh_pal, pcols) in enumerate(items):
        px = 32 + (idx % 2) * (cw + 26)
        py = 90 + (idx // 2) * (ch + 14)
        txt = render_text(
            phrase,
            font_path=str(FONTS_DIR / fname),
            pixel_cols=pcols,
            palette=pal,
            use_color=use_col,
            cell_glyphs=glyphs,
            allow_combining_glyphs=use_col,
            shadow=sh,
            shadow_palette=sh_pal,
        )
        term_img = render_terminal_surface(txt, cell_w=10 if glyphs else 7, cell_h=18 if glyphs else 14, pad=10)
        canvas.paste(draw_terminal_window(title, f'thaipixel "{phrase}" --font-path ".../{fname}"', term_img, cw, ch), (px, py))

    out_path = DOCS_IMAGES / "fonts-terminal-gallery.png"
    canvas.save(out_path)
    print("Saved", out_path)


def main():
    DOCS_IMAGES.mkdir(parents=True, exist_ok=True)
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    build_hero_banner()
    build_usecase_gif()
    build_glitch_gif()
    build_modes_comparison()
    build_pixel_cols_scale()
    build_palettes_rendered()
    build_effects_showcase()
    build_fonts_gallery()
    build_fonts_terminal_gallery()
    print("All showcase assets generated in", DOCS_IMAGES)


if __name__ == "__main__":
    main()
