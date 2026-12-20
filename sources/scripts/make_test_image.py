#!/usr/bin/env python3
"""Render a visual test sheet from the built fonts (spacing of A and its
variants, the Tracing X).

    python sources/scripts/make_test_image.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
REGULAR = ROOT / "fonts" / "ttf" / "InRainbowKids-Regular.ttf"
TRACING = ROOT / "fonts" / "ttf" / "InRainbowKidsTracing-Regular.ttf"
OUT = ROOT / "documentation" / "test-frohe-weihnachten.png"

LINES = [
    "FROHE WEIHNACHTEN",
    "UND EINEN GUTEN",
    "RUTSCH INS NEUE",
    "JAHR 2027",
]
SIZE = 150
MARGIN = 60
BG, INK, LABEL = (255, 252, 247), (30, 30, 30), (140, 140, 140)


def main():
    rows = [(REGULAR, "Regular"), (TRACING, "Tracing")]
    line_h = int(SIZE * 1.45)
    width = 0
    for path, _ in rows:
        font = ImageFont.truetype(str(path), SIZE)
        width = max(width, max(int(font.getlength(t)) for t in LINES))
    width += 2 * MARGIN
    height = MARGIN * 2 + len(rows) * (len(LINES) * line_h + 80)
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    label_font = ImageFont.load_default()

    y = MARGIN
    for path, label in rows:
        draw.text((MARGIN, y), label, fill=LABEL, font=label_font)
        y += 40
        font = ImageFont.truetype(str(path), SIZE)
        for text in LINES:
            y += int(SIZE * 0.95)
            draw.text((MARGIN, y), text, font=font, fill=INK, anchor="ls")
            y += line_h - int(SIZE * 0.95)
        y += 40
    img.save(OUT, optimize=True)
    print("wrote", OUT.relative_to(ROOT), img.size)


if __name__ == "__main__":
    main()
