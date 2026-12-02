<div align="center">

[English](README.md) | **ภาษาไทย**

# Thai-Pixel

**แปลงข้อความภาษาไทยเป็น Pixel Art, งานศิลปะใน Terminal สี 24-bit (ANSI), ภาพ PNG และแบนเนอร์ FIGlet — พร้อมจัดรูปสระและวรรณยุกต์ภาษาไทยอย่างถูกต้อง**

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)
[![Shaping: HarfBuzz](https://img.shields.io/badge/Thai%20shaping-HarfBuzz%20%2F%20RAQM-00d4aa.svg)](thaipixel/shaping.py)
[![Modes: 4](https://img.shields.io/badge/modes-image%20%7C%20ansi%20%7C%20text%20%7C%20banner-ff41c3.svg)](thaipixel/cli.py)
[![Tests: 45 passed](https://img.shields.io/badge/tests-45%20passed-2ea44f.svg)](tests/)

<img src="docs/images/hero-banner.gif" alt="ภาพเคลื่อนไหวตัวอย่าง Thai-Pixel" width="100%" />

</div>

---

## ทำไมต้อง Thai-Pixel?

เครื่องมือแปลงข้อความเป็น ASCII/Pixel ทั่วไปมักเจอปัญหาสระลอย วรรณยุกต์ซ้อน หรือสระล่างขาดหายเมื่อเจอภาษาไทย (เช่น `สวัสดี`, `แพ้`, `กิ๊`) **Thai-Pixel** จัดรูปอักษรไทยผ่าน OpenType shaping (`uharfbuzz` + `freetype-py` หรือ Pillow RAQM) ก่อนแปลงผลลัพธ์เป็น 4 รูปแบบ:

- **ภาพ PNG ความละเอียดคมชัด** (`--mode image`) รองรับการไล่เฉดสี เงา เอฟเฟกต์ Glitch และลวดลายตัวอักษร
- **Terminal Art สี 24-bit** (`--mode ansi`) ใช้บล็อกครึ่งช่อง (`█▀▄`) พร้อมเงาและความปลอดภัยของเคอร์เซอร์
- **ข้อความบล็อก UTF-8 ล้วน** (`--mode text`) สำหรับบันทึกไฟล์ `.txt` หรือใช้ใน log / แชท
- **แบนเนอร์ FIGlet** (`--mode banner`) สำหรับหัวข้อเซิร์ฟเวอร์และชื่ออุปกรณ์เครือข่าย

---

## ตัวอย่างการนำไปประยุกต์ใช้งานจริง

ภาพจำลองการใช้งาน **Thai-Pixel** ในสภาพแวดล้อมยอดนิยม:

<div align="center">
  <img src="docs/images/usecase-showcase.gif" alt="ภาพจำลองการใช้งาน Thai-Pixel ในแต่ละสายงาน" width="100%" />
</div>

| รูปแบบการใช้งาน | ประโยชน์ที่ได้รับ | ตัวอย่างคำสั่ง |
|---|---|---|
| **Unix / Linux Terminal MOTD** | แต่งหน้าต้อนรับใน `~/.bashrc`, `~/.zshrc` หรือคู่กับ `fastfetch` | `thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow` |
| **Router, Switch & Server SSH** | แยกแยะเครื่อง Production / Core Router ทันทีเมื่อ SSH (`/etc/motd`) | `thaipixel "เซิร์ฟเวอร์-01" --mode ansi --palette amber-crt --shadow --shadow-palette mono-white` |
| **Raspberry Pi & Homelab** | ติดป้ายชื่อบอร์ด Pi-hole, Home Assistant หรือโหนด Homelab | `thaipixel "พายน้อย v5" --mode ansi --palette gameboy --shadow --shadow-palette unix-green` |
| **Discord Server & Bot** | การ์ดต้อนรับสมาชิกใหม่ ข้อความประกาศ และหัวข้อห้องแชท | `thaipixel "ยินดีต้อนรับสู่ Discord" --mode image --palette cyan-white --shadow` |
| **Influencer / GitHub / OBS Profile** | ปก GitHub Profile README, ป้าย Live บน OBS และภาพหน้าปกคอนเทนต์ | `thaipixel "สตรีมสด" --mode image --palette neon-yellow-pink --glitch 0.35 --seed 7 --shadow` |
| **CLI Splash & เกม Retro** | หน้าจอเปิดตัวโปรแกรม Python CLI หรือไตเติลเกม 8-bit ภาษาไทย | `thaipixel "เกมโอเวอร์" --mode image --glitch 0.55 --seed 42` |
| **CI/CD & Dev Containers** *(แนะนำเพิ่ม)* | หัวข้อแบ่งขั้นตอนใน CI Pipeline หรือหน้าต้อนรับ Docker/DevContainer | `thaipixel "BUILD OK" --mode banner --banner-font ansi_shadow` |
| **ต้นแบบจอ E-Ink / LED Matrix** *(แนะนำเพิ่ม)* | ทดสอบความอ่านง่ายของตัวอักษรไทยบนกริดพิกเซลความละเอียดต่ำแบบกำหนดคอลัมน์ | `thaipixel "สวัสดี" --mode text --pixel-cols 30` |

---

## การติดตั้ง

ใช้ Python 3.9 ขึ้นไป ทั้งสองวิธีติดตั้ง Pillow ให้อัตโนมัติ ไม่ต้องติดตั้ง Pillow แยก

### ทางเลือกที่ 1: ติดตั้งจาก GitHub โดยตรง

วิธีนี้ต้องติดตั้ง Git ไว้ในเครื่องก่อน และไม่ต้องดาวน์โหลดหรือแตกไฟล์ repository เอง

```powershell
# ไปยังโฟลเดอร์ที่ต้องการเก็บ virtual environment
New-Item -ItemType Directory -Force D:\Thai-Pixel
Set-Location D:\Thai-Pixel

# สร้างและเปิดใช้ virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# ติดตั้ง Thai-Pixel พร้อมตัวจัดรูปอักษรไทยและโหมดแบนเนอร์
python -m pip install "thaipixel[thai-shaping,banner] @ git+https://github.com/dejchai/Thai-Pixel.git"

# ทดสอบใช้งาน
python -m thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow

# ออกจาก virtual environment เมื่อใช้งานเสร็จ
deactivate
```

### ทางเลือกที่ 2: ดาวน์โหลด ZIP แล้วติดตั้งจากไฟล์

1. เปิด PowerShell แล้วสร้างโฟลเดอร์สำหรับติดตั้ง หากต้องการใช้ path อื่น ให้แก้ `D:\Thai-Pixel` ในคำสั่งให้ตรงกับโฟลเดอร์ของคุณ:

   ```powershell
   # 1. เข้าโฟลเดอร์ที่ต้องการติดตั้ง
   New-Item -ItemType Directory -Force D:\Thai-Pixel
   Set-Location D:\Thai-Pixel

   # 2. สร้าง virtual environment (ทำครั้งเดียว)
   python -m venv .venv

   # 3. เปิด virtual environment
   .\.venv\Scripts\Activate.ps1

   # 4. อัปเกรด pip (ถ้าต้องการ)
   python -m pip install --upgrade pip
   ```

2. ดาวน์โหลด [ไฟล์ ZIP ของโปรเจกต์](https://github.com/dejchai/Thai-Pixel/archive/refs/heads/main.zip) เมื่อดาวน์โหลดเสร็จ ให้เปิดโฟลเดอร์ Downloads คลิกขวาที่ `Thai-Pixel-main.zip` แล้วเลือก **Extract All...** จากนั้นเลือกโฟลเดอร์ปลายทางเป็น `D:\Thai-Pixel` ซึ่งสร้างไว้ในขั้นตอนที่ 1 แล้วกด **Extract**

3. กลับไปที่ PowerShell ซึ่งอยู่ใน `D:\Thai-Pixel` แล้วเข้าไปยังโฟลเดอร์ชั้นในสุดที่มี `pyproject.toml` ตัวอย่างโครงสร้างหลังแตกไฟล์อาจเป็น `D:\Thai-Pixel\Thai-Pixel-main\Thai-Pixel-main\pyproject.toml`:

   ```powershell
   # ตัวอย่างกรณีมีโฟลเดอร์ Thai-Pixel-main ซ้อนกัน 2 ชั้น
   Set-Location .\Thai-Pixel-main\Thai-Pixel-main

   # ตรวจสอบว่ามี pyproject.toml ในโฟลเดอร์นี้
   Get-ChildItem .\pyproject.toml
   ```

   ถ้าโฟลเดอร์ของคุณมี `Thai-Pixel-main` เพียงชั้นเดียว ให้ใช้ `Set-Location .\Thai-Pixel-main` แทน หากคำสั่งตรวจสอบไม่พบ `pyproject.toml` แสดงว่ายังอยู่ผิดโฟลเดอร์ ให้เข้าไปอีกชั้นแล้วตรวจใหม่ก่อนติดตั้ง

4. เมื่อตรวจพบ `pyproject.toml` แล้ว ให้ติดตั้งและทดสอบจากโฟลเดอร์นั้น:

   ```powershell
   # ติดตั้งแบบ editable พร้อม extras
   python -m pip install -e ".[thai-shaping,banner]"

   # ทดสอบใช้งาน (ใช้ python -m แทน thaipixel.exe โดยตรง)
   python -m thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow

   # ออกจาก virtual environment เมื่อใช้งานเสร็จ
   deactivate
   ```

หาก PowerShell บล็อกการเปิดใช้งาน `Activate.ps1` ให้รันคำสั่งต่อไปนี้ในหน้าต่าง PowerShell เดิม แล้วลอง activate อีกครั้ง:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

`-Scope Process` มีผลเฉพาะหน้าต่าง PowerShell ปัจจุบัน ส่วน `thai-shaping` จะติดตั้ง `uharfbuzz` และ `freetype-py` เพื่อช่วยจัดรูปสระและวรรณยุกต์ภาษาไทยเมื่อ Pillow ไม่มี `libraqm`

---

## เริ่มต้นใช้งานอย่างรวดเร็ว

เปิด PowerShell ในโฟลเดอร์ติดตั้ง แล้วเปิดใช้งาน virtual environment:

```powershell
Set-Location D:\Thai-Pixel
.\.venv\Scripts\Activate.ps1
```

รันคำสั่งผ่าน `thaipixel`:

```powershell
thaipixel "System Ready!" --mode banner --banner-font ansi_shadow
```

หรือเรียกผ่าน Python module:

```powershell
python -m thaipixel "System Ready!" --mode banner --banner-font ansi_shadow
```

ทั้งสองคำสั่งทำงานเหมือนกัน หากเรียก `thaipixel` ไม่ได้ ให้ใช้ `python -m thaipixel`

```powershell
thaipixel "สวัสดี" --mode image --palette unix-green --output greeting.png
thaipixel "ระบบพร้อม" --mode ansi --palette unix-green --shadow
thaipixel "สวัสดี" --mode text --pixel-cols 80
```

ค่าเริ่มต้นของ `--mode` คือ `ansi` โหมด `image` จะบันทึกเป็น `out.png` โดยอัตโนมัติ ส่วน `text` และ `ansi` จะแสดงผลออกหน้าจอ (หรือบันทึกลงไฟล์ UTF-8 เมื่อระบุ `--output`)

---

## แกลเลอรีผลลัพธ์และฟีเจอร์ทั้งหมด

### 1. โหมดการแสดงผล (`--mode`)

<img src="docs/images/modes-comparison.png" alt="เปรียบเทียบทั้ง 4 โหมด image, ansi, text, banner" width="100%" />

### 2. การปรับความละเอียดกริดพิกเซล (`--pixel-cols`)

ปรับ `--pixel-cols` เพื่อเลือกความกระทัดรัดหรือความคมชัดของตัวอักษร (`20` ถึง `120+` คอลัมน์):

<img src="docs/images/pixel-cols-scale.png" alt="เปรียบเทียบความละเอียด 20, 30, 40, 80, 120 คอลัมน์" width="100%" />

### 3. ชุดสีมาตรฐานทั้ง 10 แบบ (`--palette`)

<img src="docs/images/palettes-rendered.png" alt="ตัวอย่างข้อความไทยบนชุดสีทั้ง 10 แบบ" width="100%" />

<details>
<summary>ดูตารางรหัสสี Hex ของแต่ละชุดสี (SVG)</summary>

![Thai-Pixel palette gallery](docs/images/palette-gallery.svg)

</details>

### 4. เอฟเฟกต์ Glitch, เงา และลวดลายตัวอักษร (`--glitch`, `--shadow`, `--cell-glyphs`)

<img src="docs/images/glitch-demo.gif" alt="ภาพเคลื่อนไหวเปรียบเทียบเอฟเฟกต์ Glitch ในโหมดรูปภาพและเทอร์มินัล" width="100%" />

<img src="docs/images/effects-showcase.png" alt="ตัวอย่างการใช้ Glitch, Drop Shadow และ Cell Glyphs" width="100%" />

- `--glitch FLOAT` + `--seed INT` สร้างเอฟเฟกต์คลาดเคลื่อนของสี RGB และตัดสไลซ์แนวนอนแบบสุ่มซ้ำได้คงที่ในโหมด `image`
- `--glitch-text off|rgb|full` เพิ่มเอฟเฟกต์ขอบสี RGB และการสั่นของแถวในโหมด `ansi`
- `--shadow` + `--shadow-palette NAME` เพิ่มเงาด้านล่างขวา ใช้ได้ทั้งโหมด `image` และ `ansi`/`text`
- `--cell-glyphs CHARS` เติมลวดลายตัวอักษรซ้ำลงในรูปทรงข้อความในโหมด `image` หรือใช้แทนบล็อก `█▀▄` ในโหมด `ansi`/`text`

> **ข้อควรระวังเรื่อง Cell Glyphs:** อย่าใส่สระผสมหรือวรรณยุกต์ใน `--cell-glyphs` เพราะอาจซ้อนทับหรือทำให้ตำแหน่งเคอร์เซอร์คลาดเคลื่อน ใช้พยัญชนะหรือตัวเลขที่ไม่มีเครื่องหมายผสม เช่น `กทม`, `กขฮ๑` หรือ `cpu` หากต้องการให้เทอร์มินัลจัดคอลัมน์ได้แม่นยำที่สุด ให้ใช้ตัวอักษรความกว้างช่องเดียวเพียง 1 ตัว ทั้งนี้อักษรไทยในโหมด `ansi` อาจแสดงคำเตือนเรื่องการจัดตำแหน่ง เพราะแต่ละฟอนต์เทอร์มินัลวัดความกว้างไม่เหมือนกัน

### 5. ตัวอย่างคำสั่งพร้อมผลลัพธ์ (คัดลอกไปใช้ได้)

ดาวน์โหลดฟอนต์จากลิงก์ที่แสดงเหนือคำสั่ง แล้วบันทึกไว้ตาม path ใน `--font-path` หรือแก้ path ให้ตรงกับตำแหน่งที่บันทึกไฟล์ ลองนำเมาส์ไปวางบนชื่อตัวเลือกด้านล่างเพื่อดูคำอธิบายเพิ่มเติม

#### แบนเนอร์ FIGlet

```powershell
python -m thaipixel "BUILD OK" --mode banner --banner-font ansi_shadow
```

ผลลัพธ์:

```text
██████╗ ██╗   ██╗██╗██╗     ██████╗      ██████╗ ██╗  ██╗
██╔══██╗██║   ██║██║██║     ██╔══██╗    ██╔═══██╗██║ ██╔╝
██████╔╝██║   ██║██║██║     ██║  ██║    ██║   ██║█████╔╝
██╔══██╗██║   ██║██║██║     ██║  ██║    ██║   ██║██╔═██╗
██████╔╝╚██████╔╝██║███████╗██████╔╝    ╚██████╔╝██║  ██╗
╚═════╝  ╚═════╝ ╚═╝╚══════╝╚═════╝      ╚═════╝ ╚═╝  ╚═╝
```

#### ข้อความไทยในเทอร์มินัล พร้อมฟอนต์และลวดลายตัวอักษร

ฟอนต์: [`thaipixel/fonts/TorsilpThaiMai.ttf`](https://www.f0nt.com/release/torsilp-thaimai/ "ดาวน์โหลดฟอนต์ Torsilp ThaiMai")

```powershell
python -m thaipixel "กรุงเทพ" --mode ansi --font-path "thaipixel/fonts/TorsilpThaiMai.ttf" --pixel-cols 100 --palette ice-terminal --shadow --shadow-palette cga --cell-glyphs "กทม"
```

<img src="docs/images/bkk.png" alt="ภาพแคปหน้าจอจริงจาก Windows Terminal ของผลลัพธ์ Thai-Pixel" width="100%" />

#### ภาพลายตัวอักษรภายในรูปทรงข้อความ

ฟอนต์: [`thaipixel/fonts/SOV_it.ttf`](https://www.f0nt.com/2026/11/sov_it/ "ดาวน์โหลดฟอนต์ SOV_it")

```powershell
python -m thaipixel "ติดใจ" --mode image --cell-glyphs "กขฮ๑" --font-path "thaipixel/fonts/SOV_it.ttf" --pixel-cols 120 --palette mono-white --output docs/images/samples/cell-glyph-tidjai.png
```

<img src="docs/images/samples/cell-glyph-tidjai.png" alt="ข้อความติดใจในรูปทรงพิกเซลที่เติมด้วยลวดลาย กขฮ๑" width="100%" />

#### เอฟเฟกต์เทอร์มินัลด้วยฟอนต์พิกเซล

ฟอนต์: [`thaipixel/fonts/2005_iannnnnCPU.ttf`](https://www.f0nt.com/release/iannnnncpu-2005/ "ดาวน์โหลดฟอนต์ 2005_iannnnnCPU")

```powershell
python -m thaipixel "ซีพียู" --mode ansi --cell-glyphs "cpu" --font-path "thaipixel/fonts/2005_iannnnnCPU.ttf" --pixel-cols 80 --palette gameboy --shadow --shadow-palette neon-yellow-pink
```

<details>
<summary>ดูผลลัพธ์ในเทอร์มินัล (หน้าจอแคบอาจปรับความกว้างพิกเซลให้อัตโนมัติ)</summary>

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
      ucpucpucpucpucpu░░   ucpucpucp░░pucpucpuc░░cpucpucpucpucpuc░░
      pucpucpucpucpucp░░   pucpucpuc░░cpucpucpu░░ucpucpucpucpucpu░░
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

#### ตัวเลือกที่ปรับแต่งได้

| วางเมาส์บนตัวเลือก | ตัวเลือกและคำอธิบาย |
|---|---|
| <abbr title="เลือกรูปแบบผลลัพธ์ที่ต้องการ">`--mode`</abbr> | `image`, `ansi`, `text` หรือ `banner` |
| <abbr title="เลือกชุดสีไล่เฉดที่มีให้">`--palette`</abbr> | `neon-yellow-pink`, `cyan-white`, `green-purple`, `mono-white`, `unix-green`, `amber-crt`, `cga`, `commodore`, `gameboy` หรือ `ice-terminal` |
| <abbr title="กำหนดความกว้างของกริดพิกเซล โหมด ansi อาจปรับค่าให้พอดีกับหน้าจอ">`--pixel-cols`</abbr> | จำนวนเต็มบวก ยิ่งมากยิ่งเก็บรายละเอียดได้มาก |
| <abbr title="ใช้ชุดตัวอักษรซ้ำเป็นลวดลายภายในข้อความ">`--cell-glyphs`</abbr> | ใช้ตัวอักษรหรือตัวเลข หลีกเลี่ยงสระและวรรณยุกต์ และเลือกตัวกว้างช่องเดียวเมื่อใช้ในเทอร์มินัล |
| <abbr title="โหลดฟอนต์ TrueType หรือ OpenType ที่ดาวน์โหลดมา">`--font-path`</abbr> | path ของไฟล์ `.ttf` หรือ `.otf` ดูลิงก์ดาวน์โหลดฟอนต์ด้านบน |
| <abbr title="เพิ่มเงาด้านล่างขวา ต้องเปิด --shadow ก่อนจึงเลือกชุดสีเงาได้">`--shadow` / `--shadow-palette`</abbr> | `--shadow` เปิดเงา และเลือกชุดสีใดก็ได้ให้เงาผ่าน `--shadow-palette` |
| <abbr title="เลือกฟอนต์ FIGlet ในโหมด banner">`--banner-font`</abbr> | ฟอนต์ FIGlet ที่ติดตั้งไว้ เช่น `ansi_shadow` หรือ `slant` |

---

## ฟอนต์และเครดิตผู้ออกแบบ

Thai-Pixel มาพร้อม **ฟอนต์โอเพนซอร์ส SIL OFL 1.1 จำนวน 2 ฟอนต์** ใน `thaipixel/fonts/` (`sarabun-bold` ค่าเริ่มต้น และ `noto-sans-thai`) เรียกใช้ผ่าน `--font`:

```powershell
thaipixel "นาโต้" --mode image --font noto-sans-thai --palette cyan-white --output nato.png
```

และสามารถใช้ฟอนต์ `.ttf` หรือ `.otf` ภาษาไทยอื่นได้อิสระผ่าน `--font-path` (โปรแกรมจะไม่แอบสลับไปใช้ฟอนต์อื่นโดยไม่แจ้ง):

```powershell
thaipixel "อนาคตในอดีต" --mode image --font-path "path/to/font.ttf" --output custom.png
```

### ตัวอย่างผลลัพธ์ฟอนต์ทั้ง 13 แบบ

<img src="docs/images/fonts-gallery.png" alt="ตัวอย่างการเรนเดอร์ฟอนต์ภาษาไทยทั้ง 13 แบบ" width="100%" />

<details>
<summary>ดูตัวอย่างการเรนเดอร์ฟอนต์ในโหมด Terminal และ Cell-Glyphs (10 ตัวอย่าง)</summary>

<img src="docs/images/fonts-terminal-gallery.png" alt="ตัวอย่างฟอนต์ในโหมด Terminal และ Cell-Glyphs" width="100%" />

</details>

### เครดิตและลิงก์ดาวน์โหลดฟอนต์จากผู้สร้างโดยตรง

เพื่อเคารพลิขสิทธิ์และเงื่อนไขการเผยแพร่ของนักออกแบบฟอนต์ **ตัวแพ็กเกจจะรวมเฉพาะ `Sarabun-Bold.ttf` และ `NotoSansThai.ttf` (SIL OFL 1.1) เท่านั้น** สำหรับฟอนต์สไตล์พิเศษอื่นๆ ที่แสดงในตัวอย่างด้านบน ผู้ใช้สามารถดาวน์โหลดได้โดยตรงจากเว็บไซต์ของผู้สร้างแล้วระบุผ่าน `--font-path`:

| ชื่อฟอนต์ | สไตล์ | ผู้ออกแบบ / สตูดิโอ | สรุปลิขสิทธิ์ | ลิงก์ต้นทาง / ดาวน์โหลด |
|---|---|---|---|---|
| **Sarabun-Bold** *(รวมในแพ็กเกจ)* | ตัวไม่มีหัวสมัยใหม่ (`--font sarabun-bold`) | Cadson Demak / ศุภกิจ เฉลิมลาภ | SIL OFL 1.1 | [Google Fonts](https://fonts.google.com/specimen/Sarabun) · [GitHub](https://github.com/cadsondemak/Sarabun) |
| **NotoSansThai** *(รวมในแพ็กเกจ)* | ฟอนต์มาตรฐานอ่านง่าย (`--font noto-sans-thai`) | Google Noto Project / Monotype | SIL OFL 1.1 | [Google Fonts](https://fonts.google.com/specimen/Noto+Sans+Thai) · [GitHub](https://github.com/notofonts/thai) |
| **SM Pixxa** | พิกเซลฟอนต์คลาสสิก 10px | Pol Udomwittayanukul &amp; Chayanon Ruamcharoen (Saa3) | ใช้ฟรีเพื่อการศึกษา / ไม่ใช่เชิงพาณิชย์ (ตรวจสอบหน้าผู้สร้าง) | [f0nt.com — SM Pixxa](https://www.f0nt.com/release/sm-pixxa/) |
| **FC Retrofit** | ย้อนยุคอวกาศ Retro-futurism | Fontcraft (จุติพงศ์ ภูสุมาศ) | ใช้ฟรีส่วนตัว; เชิงพาณิชย์ซื้อสิทธิ์เพิ่มเติม | [f0nt.com — FC Retrofit](https://www.f0nt.com/release/fc-retrofit/) · [Fontcraft](https://www.fontcraftstudio.com/) |
| **Torsilp ThaiMai** | ฟอนต์ตกแต่งลวดลายไทย | โรงเรียนสอนศิลปะทอศิลป์ (ระจัน) | ใช้ฟรีส่วนตัวและเชิงพาณิชย์ (ตามหน้าเผยแพร่ f0nt.com) | [f0nt.com — Torsilp ThaiMai](https://www.f0nt.com/release/torsilp-thaimai/) |
| **Torsilp Khitthueng Samoe** | ฟอนต์ลายมือเขียนหวัด | โรงเรียนสอนศิลปะทอศิลป์ (ระจัน) | ใช้ฟรีส่วนตัวและเชิงพาณิชย์ (ตามหน้าเผยแพร่ f0nt.com) | [f0nt.com — Torsilp Khitthueng Samoe](https://www.f0nt.com/release/torsilp-khitthueng-samoe/) |
| **SOV_Maimee** | ฟอนต์ทดลอง Negative Space | uvSOV (วรวุฒิ ธนวัฒนาวนิช) | SIL OFL | [f0nt.com — SOV_Maimee](https://www.f0nt.com/2026/04/sov_maimee/) |
| **SOV_it** | ฟอนต์บล็อกกำแพงอิฐ | uvSOV (วรวุฒิ ธนวัฒนาวนิช) | SIL OFL | [f0nt.com — SOV_it](https://www.f0nt.com/2026/11/sov_it/) |
| **LMF Padthai (Demo)** | ฟอนต์ลายมือน่ารัก (Demo) | First (ลายมือเฟิร์ส) | Demo ใช้ฟรีส่วนตัว; เชิงพาณิชย์ใช้เวอร์ชันเต็ม | [f0nt.com — LMF Padthai](https://www.f0nt.com/2026/04/68541/) |
| **MN Nugget &amp; Italic** | ฟอนต์หัวขมวดตัวหนา (+ ตัวเอียง) | มานี มีฟอนต์ (ศรัณยพัชร์ ธารีสิทธิ์) | ใช้ฟรีส่วนตัวที่ไม่เกิดรายได้; เชิงพาณิชย์มีใบอนุญาต | [f0nt.com — MN Nugget](https://www.f0nt.com/2026/03/mn-nugget/) |
| **2005_iannnnnCPU** | พิกเซล 8-บิต | iannnnn (ปรัชญา สิงห์โต) | ฟรี / เพื่อการศึกษา (ตรวจสอบเงื่อนไขหน้า f0nt.com) | [f0nt.com — iannnnnCPU](https://www.f0nt.com/release/iannnnncpu-2005/) |
| **2005_iannnnnSME** | พิกเซลหน้าจอดิจิทัล LCD | iannnnn (ปรัชญา สิงห์โต) | ฟรี / เพื่อการศึกษา (ตรวจสอบเงื่อนไขหน้า f0nt.com) | [f0nt.com — iannnnnSME](https://www.f0nt.com/release/iannnnn-sme-2005/) |

---

## คู่มือคำสั่ง CLI ทั้งหมด

| Option | ค่าเริ่มต้น | โหมดที่รองรับ | คำอธิบาย |
|---|---|---|---|
| `text` | *(จำเป็นต้องระบุ)* | ทุกโหมด | ข้อความที่ต้องการแปลง |
| `--mode` | `ansi` | ทุกโหมด | โหมดแสดงผล: `image`, `ansi`, `text` หรือ `banner` |
| `--pixel-cols N` | `80` | `image`, `ansi`, `text` | ความกว้างกริดพิกเซล (ในโหมด `ansi` จะปรับไม่ให้เกินความกว้างจอ) |
| `--output-width N` | `1200` | `image` | ความกว้างของไฟล์ภาพ PNG ปลายทาง (พิกเซล) |
| `--output PATH` | `out.png` / stdout | ทุกโหมด | บันทึกเป็นไฟล์ PNG (`image`) หรือ UTF-8 plain text (`text`, `ansi`, `banner`) |
| `--palette NAME` | `neon-yellow-pink` | `image`, `ansi`, `text` | เลือกชุดสีไล่เฉดมาตรฐานทั้ง 10 แบบ |
| `--font NAME` | `sarabun-bold` | `image`, `ansi`, `text` | เลือกฟอนต์ที่รวมในแพ็กเกจ: `sarabun-bold` หรือ `noto-sans-thai` |
| `--font-path PATH` | `None` | `image`, `ansi`, `text` | ระบุ path ของไฟล์ `.ttf` / `.otf` เอง (ใช้คู่กับ `--font` ไม่ได้) |
| `--cell-glyphs CHARS` | `None` | `image`, `ansi`, `text` | ตัวอักษรซ้ำแทนบล็อก `█▀▄` ในเทอร์มินัล หรือเติมเป็นลายพื้นผิวในภาพ |
| `--shadow` | `False` | `image`, `ansi`, `text` | เพิ่มเงาด้านล่างขวา |
| `--shadow-palette NAME` | `None` | `image`, `ansi`, `text` | กำหนดชุดสีเฉพาะของเงา (ต้องใช้คู่กับ `--shadow`) |
| `--glitch FLOAT` | `0.0` | `image` | ความแรงเอฟเฟกต์ Glitch ในภาพ PNG |
| `--glitch-text MODE` | `off` | `ansi`, `text` | เอฟเฟกต์ Glitch ในเทอร์มินัล: `off`, `rgb` หรือ `full` |
| `--seed INT` | `None` | `image`, `ansi`, `text` | ล็อกค่าสุ่มเพื่อให้ผล Glitch เหมือนเดิมทุกครั้ง |
| `--safe` | `False` | `ansi` | ปิดสี ตัดความกว้างไม่ให้ล้นจอ และบังคับใช้บล็อกมาตรฐาน `█▀▄` |
| `--plain`, `--no-ansi` | `False` | `ansi` | ปิดการส่งรหัสสี ANSI |
| `--banner-font NAME` | `ansi_shadow` | `banner` | ชื่อฟอนต์ FIGlet (`pyfiglet`) |
| `--banner-width N` | `80` | `banner` | ความกว้างสูงสุดของแบนเนอร์เป็นจำนวนคอลัมน์ |

<details>
<summary>คำแนะนำการใช้งานบน Terminal และ Windows PowerShell</summary>

- โหมด `ansi` จะส่งรหัสสี 24-bit เฉพาะเมื่อ stdout เป็นเทอร์มินัลที่รองรับ (เช่น Windows Terminal ที่มี `WT_SESSION` หรือ Unix `TERM`) หาก redirect ลงไฟล์หรือส่ง `--output` จะได้ข้อความ UTF-8 ล้วนโดยไม่มีรหัสสีปน
- ในโหมด `ansi` ค่า `--pixel-cols` จะถูกจำกัดไม่ให้เกิน `terminal_width - 2` (บวกพื้นที่เงา) พร้อมแจ้งเตือนทาง `stderr`
- การใส่ตัวอักษรไทยหรือสระผสมใน `--cell-glyphs` ในโหมด `ansi` จะมีคำเตือนเรื่องเคอร์เซอร์ทาง `stderr` แนะนำให้ใช้ฟอนต์เทอร์มินัลแบบ Monospace เพื่อไม่ให้คอลัมน์เยื้อง

</details>

---

## Python API

```python
from thaipixel import render_image, render_text, render_thai

# 1. สร้างภาพ PNG พร้อมเงาและ Glitch ที่ทำซ้ำได้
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

# 2. สร้างข้อความ ANSI 24-bit หรือ Plain Text
ansi_art = render_thai("ระบบพร้อม", mode="ansi", palette="unix-green", shadow=True)
plain_art = render_text("สวัสดี", use_color=False, pixel_cols=60)

# 3. กำหนดสีไล่เฉดเอง (ทับ palette) และใส่ลายตัวอักษร
custom = render_image(
    "แพ้ = ชนะ",
    color_top=(0, 255, 180),
    color_bottom=(120, 80, 255),
    bg=(10, 14, 20),
    cell_glyphs="กขฮ",
)
```

---

## การทดสอบและสร้างภาพตัวอย่างซ้ำ

รันชุดทดสอบทั้งหมด:

```powershell
python -m pytest tests/ -q
```

คำสั่งทดสอบครบทุก option อยู่ใน [test.txt](test.txt) และสามารถสร้างภาพตัวอย่าง/GIF ใน `docs/images/` ใหม่ทั้งหมดด้วย:

```powershell
python scripts/generate_showcase.py
```

<details>
<summary>หมายเหตุสำหรับนักพัฒนา</summary>

- ตรวจสอบว่า Python เรียกใช้โค้ดจากโฟลเดอร์นี้ด้วย `python -c "import thaipixel; print(thaipixel.__file__)"`
- เมื่อ Pillow ไม่มี `libraqm` ระบบจะสลับไปใช้ `uharfbuzz` + `freetype-py` ให้อัตโนมัติ
- ในชุดทดสอบปัจจุบัน การรัน `pytest -v` อาจติด error ใน `test_terminal_width_is_clamped` จาก mock ของ `shutil.get_terminal_size` ที่ไม่รับคีย์เวิร์ด `fallback` แนะนำให้ใช้ `-q`

</details>
