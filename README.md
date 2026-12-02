<div align="center">

**English** | [ภาษาไทย](README.th.md)

# Thai-Pixel

**Turn Thai text into crisp pixel art, 24-bit ANSI terminal art, PNGs, and FIGlet banners — with proper Thai vowel & tone-mark shaping.**

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)
[![Shaping: HarfBuzz](https://img.shields.io/badge/Thai%20shaping-HarfBuzz%20%2F%20RAQM-00d4aa.svg)](thaipixel/shaping.py)
[![Modes: 4](https://img.shields.io/badge/modes-image%20%7C%20ansi%20%7C%20text%20%7C%20banner-ff41c3.svg)](thaipixel/cli.py)
[![Tests: 45 passed](https://img.shields.io/badge/tests-45%20passed-2ea44f.svg)](tests/)

<img src="docs/images/hero-banner.gif" alt="Thai-Pixel animated hero showcase" width="100%" />

</div>

---

## Why Thai-Pixel?

Most ASCII/pixel text generators break Thai script because combining vowels and tone marks (like `สวัสดี`, `แก้`, `หลุด`) float away or collide without OpenType shaping. **Thai-Pixel** shapes Thai text properly via `uharfbuzz` + `freetype-py` (or Pillow RAQM when available), then renders it cleanly as:

- **High-res Pixel PNGs** (`--mode image`) with gradients, shadows, glitch shaders, and custom glyph textures
- **24-bit ANSI Terminal Art** (`--mode ansi`) with half-block pixels (`█▀▄`), drop shadows, and cursor-safety guards
- **Plain UTF-8 Text Blocks** (`--mode text`) for logs, chat messages, and `.txt` banners
- **FIGlet Banners** (`--mode banner`) for ASCII/box-drawing host headers

---

## Real-World Use Cases

Where do developers, sysadmins, and creators use **Thai-Pixel**?

<div align="center">
  <img src="docs/images/usecase-showcase.gif" alt="Thai-Pixel real-world use cases animation" width="100%" />
</div>

| Use Case | How Thai-Pixel Helps | Example Command |
|---|---|---|
| **Unix / Linux Terminal MOTD** | Add a Thai greeting to `~/.bashrc`, `~/.zshrc`, or `fastfetch` | `thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow` |
| **Router & Server SSH Banner** | Spot production servers & core routers immediately on login (`/etc/motd`) | `thaipixel "เซิร์ฟเวอร์-01" --mode ansi --palette amber-crt --shadow --shadow-palette mono-white` |
| **Raspberry Pi & Homelab** | Brand your Pi-hole, Home Assistant, or homelab SSH node | `thaipixel "พายน้อย v5" --mode ansi --palette gameboy --shadow --shadow-palette unix-green` |
| **Discord Server & Bots** | Welcome cards, role announcements, and channel dividers | `thaipixel "ยินดีต้อนรับสู่ Discord" --mode image --palette cyan-white --shadow` |
| **Creator / GitHub / OBS Profile** | GitHub Profile README banners, Twitch/OBS overlays, YouTube titles | `thaipixel "สตรีมสด" --mode image --palette neon-yellow-pink --glitch 0.35 --seed 7 --shadow` |
| **CLI Splash & Retro Games** | Startup headers in Python CLI tools or 8-bit Thai indie games | `thaipixel "เกมโอเวอร์" --mode image --glitch 0.55 --seed 42` |
| **CI/CD & Dev Containers** *(Extra)* | Highlight build stages in CI logs or Docker/DevContainer welcome screens | `thaipixel "BUILD OK" --mode banner --banner-font ansi_shadow` |
| **E-Ink / LED Matrix Prototyping** *(Extra)* | Preview crisp 1-bit/pixel-grid Thai layouts at exact column counts | `thaipixel "สวัสดี" --mode text --pixel-cols 30` |

---

## Installation

Python 3.9 or newer is required. Both installation methods install Pillow automatically; you do not need to install it separately.

### Option 1: Install directly from GitHub

Git must be installed. You do not need to download or extract the repository yourself.

```powershell
# Go to the folder where you want to keep the virtual environment
New-Item -ItemType Directory -Force D:\Thai-Pixel
Set-Location D:\Thai-Pixel

# Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install Thai-Pixel with Thai shaping and banner support
python -m pip install "thaipixel[thai-shaping,banner] @ git+https://github.com/dejchai/Thai-Pixel.git"

# Test it
python -m thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow

# Leave the virtual environment when finished
deactivate
```

### Option 2: Download the ZIP and install from the files

1. Open PowerShell and create the installation folder. If you want to use another path, update `D:\Thai-Pixel` in the commands:

   ```powershell
   # 1. Go to the folder where you want to install the project
   New-Item -ItemType Directory -Force D:\Thai-Pixel
   Set-Location D:\Thai-Pixel

   # 2. Create a virtual environment (once)
   python -m venv .venv

   # 3. Activate the virtual environment
   .\.venv\Scripts\Activate.ps1

   # 4. Upgrade pip (optional)
   python -m pip install --upgrade pip
   ```

2. Download the [project ZIP](https://github.com/dejchai/Thai-Pixel/archive/refs/heads/main.zip). When the download finishes, open your Downloads folder, right-click `Thai-Pixel-main.zip`, and select **Extract All...**. Set the destination to `D:\Thai-Pixel`, the folder created in step 1, then click **Extract**.

3. Return to PowerShell, which should still be in `D:\Thai-Pixel`, and enter the innermost folder containing `pyproject.toml`. For example, the extracted folder structure may be `D:\Thai-Pixel\Thai-Pixel-main\Thai-Pixel-main\pyproject.toml`:

   ```powershell
   # Example when Thai-Pixel-main is nested two levels deep
   Set-Location .\Thai-Pixel-main\Thai-Pixel-main

   # Confirm pyproject.toml is in this folder
   Get-ChildItem .\pyproject.toml
   ```

   If your folder contains only one `Thai-Pixel-main` directory, use `Set-Location .\Thai-Pixel-main` instead. If the check cannot find `pyproject.toml`, you are in the wrong folder; enter the next nested folder and check again before installing.

4. After confirming `pyproject.toml` is present, install and test from that folder:

   ```powershell
   # Install in editable mode with the required extras
   python -m pip install -e ".[thai-shaping,banner]"

   # Test it (use python -m instead of running thaipixel.exe directly)
   python -m thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow

   # Leave the virtual environment when finished
   deactivate
   ```

If PowerShell blocks `Activate.ps1`, run the following in the same PowerShell window, then try activating again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

`-Scope Process` applies only to the current PowerShell window. The `thai-shaping` extra installs `uharfbuzz` and `freetype-py` to improve Thai vowel and tone-mark shaping when Pillow is built without `libraqm`.

---

## Quick Start

Open PowerShell in the installation folder and activate the virtual environment:

```powershell
Set-Location D:\Thai-Pixel
.\.venv\Scripts\Activate.ps1
```

Run the command with `thaipixel`:

```powershell
thaipixel "System Ready!" --mode banner --banner-font ansi_shadow
```

Or run it as a Python module:

```powershell
python -m thaipixel "System Ready!" --mode banner --banner-font ansi_shadow
```

Both commands do the same thing. If `thaipixel` is not found, use `python -m thaipixel`.

```powershell
thaipixel "สวัสดี" --mode image --palette unix-green --output greeting.png
thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow
thaipixel "สวัสดี" --mode text --pixel-cols 80
```

Default `--mode` is `ansi`. Image mode defaults to `out.png`; `text` and `ansi` print to stdout unless `--output` saves a UTF-8 file.

---

## Visual Showcase

### 1. Output Modes (`--mode`)

<img src="docs/images/modes-comparison.png" alt="Comparison of image, ansi, text, and banner modes" width="100%" />

### 2. Pixel Grid Resolution (`--pixel-cols`)

Adjust `--pixel-cols` to trade compactness for fine Thai stroke detail (`20` up to `120+` columns):

<img src="docs/images/pixel-cols-scale.png" alt="Comparison of pixel-cols 20, 30, 40, 80, and 120" width="100%" />

### 3. Built-in Color Palettes (`--palette`)

Choose any of the 10 retro-terminal gradient palettes:

<img src="docs/images/palettes-rendered.png" alt="All 10 built-in palettes rendered on Thai text" width="100%" />

<details>
<summary>View palette hex gradient reference (SVG)</summary>

![Thai-Pixel palette gallery](docs/images/palette-gallery.svg)

</details>

### 4. Glitch, Drop Shadows & Cell Glyphs

<img src="docs/images/glitch-demo.gif" alt="Animated image and terminal glitch comparison" width="100%" />

<img src="docs/images/effects-showcase.png" alt="Effects, shadows, and cell-glyphs showcase" width="100%" />

- `--glitch FLOAT` + `--seed INT` creates reproducible RGB channel shifts and horizontal slice glitches in `image` mode.
- `--glitch-text off|rgb|full` adds terminal edge aberration and row jitter in `ansi` mode.
- `--shadow` + `--shadow-palette NAME` adds a drop shadow in both `image` and `ansi`/`text` modes.
- `--cell-glyphs CHARS` fills the rendered silhouette with a repeating character pattern in `image` mode, or replaces `█▀▄` cells in `ansi`/`text` modes.

> **Cell glyph tip:** Do not use Thai vowel marks or tone marks in `--cell-glyphs`; combining marks can overlap or shift in terminal output. Use base consonants or digits without marks (for example, `กทม`, `กขฮ๑`, or `cpu`). For the most reliable terminal alignment, use one single-width character. Thai glyphs in `ansi` mode may still trigger a cursor-alignment warning because terminal fonts do not all measure them consistently.

### 5. Copyable Command Showcase

These examples show the command and its output. For external fonts, download them from the linked font page and save them at the path used by `--font-path` (or update that path to where you saved the file). Hover over the option names below for quick explanations.

#### FIGlet banner

```powershell
python -m thaipixel "BUILD OK" --mode banner --banner-font ansi_shadow
```

Output:

```text
██████╗ ██╗   ██╗██╗██╗     ██████╗      ██████╗ ██╗  ██╗
██╔══██╗██║   ██║██║██║     ██╔══██╗    ██╔═══██╗██║ ██╔╝
██████╔╝██║   ██║██║██║     ██║  ██║    ██║   ██║█████╔╝
██╔══██╗██║   ██║██║██║     ██║  ██║    ██║   ██║██╔═██╗
██████╔╝╚██████╔╝██║███████╗██████╔╝    ╚██████╔╝██║  ██╗
╚═════╝  ╚═════╝ ╚═╝╚══════╝╚═════╝      ╚═════╝ ╚═╝  ╚═╝
```

#### Thai terminal art with a custom font and glyph pattern

Font path: [`thaipixel/fonts/TorsilpThaiMai.ttf`](https://www.f0nt.com/release/torsilp-thaimai/ "Download Torsilp ThaiMai")

```powershell
python -m thaipixel "กรุงเทพ" --mode ansi --font-path "thaipixel/fonts/TorsilpThaiMai.ttf" --pixel-cols 100 --palette ice-terminal --shadow --shadow-palette cga --cell-glyphs "กทม"
```

<img src="docs/images/bkk.png" alt="Windows Terminal capture of Thai-Pixel output" width="100%" />

#### Image texture made from cell glyphs

Font path: [`thaipixel/fonts/SOV_it.ttf`](https://www.f0nt.com/2026/11/sov_it/ "Download SOV_it")

```powershell
python -m thaipixel "ติดใจ" --mode image --cell-glyphs "กขฮ๑" --font-path "thaipixel/fonts/SOV_it.ttf" --pixel-cols 120 --palette mono-white --output docs/images/samples/cell-glyph-tidjai.png
```

<img src="docs/images/samples/cell-glyph-tidjai.png" alt="Thai text ติดใจ rendered as a pixel silhouette filled with the กขฮ๑ glyph pattern" width="100%" />

#### Pixel-font terminal effect

Font path: [`thaipixel/fonts/2005_iannnnnCPU.ttf`](https://www.f0nt.com/release/iannnnncpu-2005/ "Download 2005_iannnnnCPU")

```powershell
python -m thaipixel "ซีพียู" --mode ansi --cell-glyphs "cpu" --font-path "thaipixel/fonts/2005_iannnnnCPU.ttf" --pixel-cols 80 --palette gameboy --shadow --shadow-palette neon-yellow-pink
```

<details>
<summary>Show terminal output (a narrow terminal may clamp the pixel width)</summary>

```text
                 ucpuc                   ucpucp
                 pucpu░░                 pucpuc░░
      pucpucpucpucpucp░░      pucpucpucpucpucpu░░
      cpucpucpucpucpuc░░      cpucpucpucpucpucp░░
      ucpucpucpucpucpu░░      ucpucpucpucpucpuc░░
      pucpucpucpucpucp░░      pucpucpucpucpucpu░░
        ░░░░░░░░░░░░░░░░        ░░░░░░░░░░░░░░░░░

puc   pucpu      cpucp   ucpucpuc        cpucpu  ucpucpuc   pucpu
cpu░░ cpucp░░    ucpuc░░ pucpucpu░░      ucpucp░░pucpucpu░░ cpucp░░
ucpu░ ucpuc░░    pucpu░░ cpucpucp░░      pucpuc░░cpucpucp░░ ucpuc░░
pucpucpucpu░░    cpucp░░ ucpucpuc░░      cpucpu░░ucpucpuc░░ pucpu░░
cpucpucpucp░░    ucpuc░░ pucpucpu░░      ucpucp░░pucpucpu░░ cpucp░░
ucpucpucpuc░░ pucpucpu░░ cpucpucp░░      pucpuc░░cpucpucp░░ ucpuc░░
  ░░░░pucpu░░ cpucpu░░░░   pucpuc░░      cpucpu░░ucp░░░░░░░ pucpu░░
      cpucp░░ ucpucp░░     cpucpu░░      ucpucp░░puc░░      cpucp░░
      ucpuc░░ pucpucpu     ucpucp░░      pucpuc░░cpucpu     ucpuc░░
      pucpu░░ cpucpucp░░   pucpuc░░      cpucpu░░ucpucp░░   pucpu░░
      cpucp░░ ucpucpuc░░   cpucpu░░      ucpucp░░pucpuc░░   cpucp░░
      ucpuc░░   ░pucpu░░   ucpucp░░ uc   pucpuc░░cpucpu░░   ucpuc░░
      pucpu░░    cpucp░░   pucpuc░░ pu░░ cpucpu░░ucpucp░░   pucpu░░
      cpucpucpucpucpuc░░   cpucpucpucpucpucpucp░░pucpucpucpucpucp░░
      ucpucpucpucpucpu░░   ucpucpucpucpucpucpuc░░cpucpucpucpucpuc░░
      pucpucpucpucpucp░░   pucpucpucpucpucpucpu░░ucpucpucpucpucpu░░
      cpucpucpucpucpuc░░   cpucpucpucpucpucpucp░░pucpucpucpucpucp░░
      ucpucpucpucpucpu░░   ucpucpucp░░pucpucpuc░░cpucpucpucpucpuc░░
      pucpucpucpucpucp░░   pucpucpuc░░cpucpucpu░░ucpucpucpucpucpu░░
        ░░░░░░░░░░░░░░░░     ░░░░░░░░░  ░░░░░░░░░  ░░░░░░░░░░░░░░░░

                                                    ucpuc   pucpu
                                                    pucpu░░ cpucp░░
                                                    cpucp░░ ucpuc░░
                                                    ucpucpucpucpu░░
                                                    pucpucpucpucp░░
                                                    cpucpucpucpuc░░
                                                      pucpucpucpu░░
                                                      cpucpucpucp░░
                                                      ucpucpucpuc░░
                                                        ░░░░░░░░░░░
```

</details>

#### What can I customize?

| Hover over | Choices and what it controls |
|---|---|
| <abbr title="Select the kind of output to create.">`--mode`</abbr> | `image`, `ansi`, `text`, or `banner` |
| <abbr title="Choose one of the built-in color gradients.">`--palette`</abbr> | `neon-yellow-pink`, `cyan-white`, `green-purple`, `mono-white`, `unix-green`, `amber-crt`, `cga`, `commodore`, `gameboy`, or `ice-terminal` |
| <abbr title="Set the pixel grid width. ANSI output may be clamped to fit your terminal.">`--pixel-cols`</abbr> | Any positive integer; larger values preserve more detail |
| <abbr title="Use a repeating character pattern inside the text silhouette or in terminal cells.">`--cell-glyphs`</abbr> | Letters or digits; avoid vowels/diacritics and prefer a single-width character for terminal alignment |
| <abbr title="Load a downloaded TrueType or OpenType font file.">`--font-path`</abbr> | A path to a `.ttf` or `.otf` file; see the linked font downloads above |
| <abbr title="Add a down-right shadow; a shadow palette only works when this flag is present.">`--shadow` / `--shadow-palette`</abbr> | `--shadow` enables the effect; choose any palette for `--shadow-palette` |
| <abbr title="Choose the FIGlet font used by banner mode.">`--banner-font`</abbr> | Any installed FIGlet font, such as `ansi_shadow` or `slant` |

---

## Fonts & Credits

Thai-Pixel bundles **two SIL OFL 1.1 open-source fonts** in `thaipixel/fonts/` (`sarabun-bold` default, and `noto-sans-thai`), selected via `--font`:

```powershell
thaipixel "นาโต้" --mode image --font noto-sans-thai --palette cyan-white --output nato.png
```

You can also load any external Thai `.ttf` or `.otf` font using `--font-path` (Thai-Pixel never silently substitutes another font):

```powershell
thaipixel "อนาคตในอดีต" --mode image --font-path "path/to/font.ttf" --output custom.png
```

### Font Gallery (13 Tested Fonts)

<img src="docs/images/fonts-gallery.png" alt="Image renders across all 13 tested Thai fonts" width="100%" />

<details>
<summary>View terminal-mode &amp; cell-glyph font renders (10 terminal cards)</summary>

<img src="docs/images/fonts-terminal-gallery.png" alt="Terminal and cell-glyph renders across Thai fonts" width="100%" />

</details>

### Font Credits & Download Links

To respect font creators' licenses and redistribution terms, **only `Sarabun-Bold.ttf` and `NotoSansThai.ttf` (SIL OFL 1.1) are bundled in the package**. All other showcase fonts above can be downloaded directly from their authors/official pages and passed via `--font-path`:

| Font | Style | Designer / Studio | License Summary | Source / Download Link |
|---|---|---|---|---|
| **Sarabun-Bold** *(bundled)* | Clean modern sans (`--font sarabun-bold`) | Cadson Demak / Suppakit Chalermlarp | SIL OFL 1.1 | [Google Fonts](https://fonts.google.com/specimen/Sarabun) · [GitHub](https://github.com/cadsondemak/Sarabun) |
| **NotoSansThai** *(bundled)* | Neutral UI sans (`--font noto-sans-thai`) | Google Noto Project / Monotype | SIL OFL 1.1 | [Google Fonts](https://fonts.google.com/specimen/Noto+Sans+Thai) · [GitHub](https://github.com/notofonts/thai) |
| **SM Pixxa** | Classic 10px Thai pixel font | Pol Udomwittayanukul &amp; Chayanon Ruamcharoen (Saa3) | Free for educational/non-commercial use (check author page) | [f0nt.com — SM Pixxa](https://www.f0nt.com/release/sm-pixxa/) |
| **FC Retrofit** | Space-Age retro-futuristic | Fontcraft (Jutipong Poosumas) | Free for personal use; commercial license available | [f0nt.com — FC Retrofit](https://www.f0nt.com/release/fc-retrofit/) · [Fontcraft](https://www.fontcraftstudio.com/) |
| **Torsilp ThaiMai** | Decorative Thai-pattern display | Torsilp Art School (Rajuntorsilp) | Free for personal &amp; commercial use (per f0nt.com release) | [f0nt.com — Torsilp ThaiMai](https://www.f0nt.com/release/torsilp-thaimai/) |
| **Torsilp Khitthueng Samoe** | Casual handwriting | Torsilp Art School (Rajuntorsilp) | Free for personal &amp; commercial use (per f0nt.com release) | [f0nt.com — Torsilp Khitthueng Samoe](https://www.f0nt.com/release/torsilp-khitthueng-samoe/) |
| **SOV_Maimee** | Experimental negative-space dots | uvSOV (Worawut Thanawatanawanich) | SIL OFL | [f0nt.com — SOV_Maimee](https://www.f0nt.com/2026/04/sov_maimee/) |
| **SOV_it** | Solid brick-wall block display | uvSOV (Worawut Thanawatanawanich) | SIL OFL | [f0nt.com — SOV_it](https://www.f0nt.com/2026/11/sov_it/) |
| **LMF Padthai (Demo)** | Playful handwritten display | First (ลายมือเฟิร์ส) | Free Demo for personal use; full version for commercial | [f0nt.com — LMF Padthai](https://www.f0nt.com/2026/04/68541/) |
| **MN Nugget &amp; Italic** | Chunky cute display (+ Italic) | MANEE MEEFONT (Sarunyapart Thareesit) | Free for non-revenue personal use; commercial license available | [f0nt.com — MN Nugget](https://www.f0nt.com/2026/03/mn-nugget/) |
| **2005_iannnnnCPU** | 8-bit digital pixel | iannnnn (Prachya Singhto) | Free / Educational (check f0nt.com release terms) | [f0nt.com — iannnnnCPU](https://www.f0nt.com/release/iannnnncpu-2005/) |
| **2005_iannnnnSME** | Digital LCD pixel | iannnnn (Prachya Singhto) | Free / Educational (check f0nt.com release terms) | [f0nt.com — iannnnnSME](https://www.f0nt.com/release/iannnnn-sme-2005/) |

---

## CLI Reference

| Option | Default | Modes | Description |
|---|---|---|---|
| `text` | *(required)* | All | Text string to render |
| `--mode` | `ansi` | All | Output mode: `image`, `ansi`, `text`, or `banner` |
| `--pixel-cols N` | `80` | `image`, `ansi`, `text` | Pixel grid width in columns (auto-clamped in `ansi` to fit terminal) |
| `--output-width N` | `1200` | `image` | Final PNG width in pixels (`image` mode only) |
| `--output PATH` | `out.png` / stdout | All | Save PNG (`image`) or UTF-8 plain text (`text`, `ansi`, `banner`) |
| `--palette NAME` | `neon-yellow-pink` | `image`, `ansi`, `text` | Built-in gradient palette (`10` options) |
| `--font NAME` | `sarabun-bold` | `image`, `ansi`, `text` | Bundled font: `sarabun-bold` or `noto-sans-thai` |
| `--font-path PATH` | `None` | `image`, `ansi`, `text` | Path to a custom `.ttf` or `.otf` font file (mutually exclusive with `--font`) |
| `--cell-glyphs CHARS` | `None` | `image`, `ansi`, `text` | Repeating glyph pattern (`█▀▄` replacement in terminal, silhouette texture in `image`); avoid Thai vowel/tone marks |
| `--shadow` | `False` | `image`, `ansi`, `text` | Add a down-right drop shadow |
| `--shadow-palette NAME` | `None` | `image`, `ansi`, `text` | Gradient palette for the shadow (requires `--shadow`) |
| `--glitch FLOAT` | `0.0` | `image` | Image RGB shift &amp; slice glitch strength |
| `--glitch-text MODE` | `off` | `ansi`, `text` | Terminal glitch style: `off`, `rgb`, or `full` |
| `--seed INT` | `None` | `image`, `ansi`, `text` | Lock glitch randomness for reproducible output |
| `--safe` | `False` | `ansi` | Plain text, width-clamped, and forced block glyphs (`█▀▄`) |
| `--plain`, `--no-ansi` | `False` | `ansi` | Disable ANSI escape color sequences |
| `--banner-font NAME` | `ansi_shadow` | `banner` | FIGlet font name (`pyfiglet`) |
| `--banner-width N` | `80` | `banner` | Maximum FIGlet banner width in columns |

<details>
<summary>Terminal &amp; Windows PowerShell Tips</summary>

- ANSI mode emits 24-bit color codes only when stdout is an interactive ANSI-capable TTY (such as Windows Terminal with `WT_SESSION` or Unix `TERM`). Piped/redirected stdout and `--output` files receive clean plain UTF-8 text.
- `--pixel-cols` in ANSI mode is automatically clamped to `terminal_width - 2` (plus shadow reserve) with a warning on `stderr`.
- Thai characters or combining marks in `--cell-glyphs` trigger a cursor-safety warning in ANSI mode; prefer a single-width, non-combining glyph (or use `--safe`) when maximum terminal alignment is critical.
- Monospace terminal fonts keep block columns aligned; proportional chat clients may wrap or shift blocks slightly.

</details>

---

## Python API

```python
from thaipixel import render_image, render_text, render_thai

# 1. Render a PNG with shadow and reproducible glitch
img = render_image(
    "สตรีมสด",
    palette="neon-yellow-pink",
    pixel_cols=120,
    output_width=1200,
    glitch=0.35,
    seed=7,
    shadow=True,
    shadow_palette="cga",
)
img.save("stream-live.png")

# 2. Render 24-bit ANSI or plain text
ansi_art = render_thai("ระบบพร้อม", mode="ansi", palette="unix-green", shadow=True)
plain_art = render_text("สวัสดี", use_color=False, pixel_cols=60)

# 3. Custom gradient colors (override palette) & glyph texture
custom = render_image(
    "แพ้ = ชนะ",
    color_top=(0, 255, 180),
    color_bottom=(120, 80, 255),
    bg=(10, 14, 20),
    cell_glyphs="กขฮ",
)
```

---

## Development &amp; Testing

Run the test suite:

```powershell
python -m pytest tests/ -q
```

Run the full command showcase in [test.txt](test.txt) or regenerate all documentation images/GIFs in `docs/images/`:

```powershell
python scripts/generate_showcase.py
```

<details>
<summary>Environment notes</summary>

- Confirm the active checkout path with `python -c "import thaipixel; print(thaipixel.__file__)"`.
- When Pillow is built without `libraqm`, Thai shaping automatically uses the `uharfbuzz` + `freetype-py` pipeline.
- Known quirk in `tests/test_cli_ansi_safety.py`: running `pytest -v` can fail in `test_terminal_width_is_clamped` if the `shutil.get_terminal_size` mock omits the `fallback` keyword; use `-q`.

</details>
