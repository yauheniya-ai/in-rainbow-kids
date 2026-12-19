#!/usr/bin/env python3
"""Render the README image (760 x 506, the size Google Fonts uses for the
"About" section of the specimen page) from the built fonts.

    python sources/scripts/make_readme_image.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
REGULAR = ROOT / "fonts" / "ttf" / "InRainbowKids-Regular.ttf"
TRACING = ROOT / "fonts" / "ttf" / "InRainbowKidsTracing-Regular.ttf"
OUT = ROOT / "documentation" / "in-rainbow-kids.png"

W, H = 760, 506
MARGIN = 40
BG, INK = (255, 252, 247), (30, 30, 30)
SCALE = 2  # draw at 2x and downsample for smooth edges


def fit(path, text, width):
    """Largest font size at which ``text`` fits in ``width`` pixels."""
    size = 400
    font = ImageFont.truetype(str(path), size)
    return size * width / font.getlength(text)


def main():
    img = Image.new("RGB", (W * SCALE, H * SCALE), BG)
    draw = ImageDraw.Draw(img)
    width = (W - 2 * MARGIN) * SCALE

    rows = [
        (REGULAR, "In Rainbow Kids"),
        (TRACING, "In Rainbow Kids"),
        (REGULAR, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        (TRACING, "abcdefghijklmnopqrstuvwxyz"),
    ]
    y = 56 * SCALE  # top margin chosen to centre the four rows vertically
    for path, text in rows:
        size = fit(path, text, width)
        font = ImageFont.truetype(str(path), size)
        y += size * 0.80  # cap height + accent room above the baseline
        draw.text((MARGIN * SCALE, y), text, font=font, fill=INK, anchor="ls")
        y += size * 0.30 + 14 * SCALE  # descender room + gap

    img = img.resize((W, H), Image.LANCZOS)
    OUT.parent.mkdir(exist_ok=True)
    img.save(OUT, optimize=True)
    print("wrote", OUT.relative_to(ROOT), f"(used {y / SCALE:.0f} of {H} px height)")


if __name__ == "__main__":
    main()
