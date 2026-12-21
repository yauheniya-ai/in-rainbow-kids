#!/usr/bin/env python3
"""Render a kerning example from the built Regular font: seven lines in seven
colours, each shown without (left) and with (right) the `kern` feature.

    python sources/scripts/make_kerning_image.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
REGULAR = ROOT / "fonts" / "ttf" / "InRainbowKids-Regular.ttf"
OUT = ROOT / "documentation" / "test-kerning.png"

# (text, colour)
LINES = [
    ("Tanne, Tal, Teich", "#ef4444"),         # red-500
    ("Erde, Uran, Sterne", "#f97316"),        # orange-500
    ("Venus, Wega, Vulkan", "#eab308"),       # yellow-500
    ("Farn, Feld, Fels", "#22c55e"),          # green-500
    ("Passwort, Pegel, Pole", "#38bdf8"),     # sky-400
    ("Yucca, Yacht, Ufer", "#1d4ed8"),        # blue-700
    ("Hydrogen, Lava, Schwefel", "#8b5cf6"),  # violet-500
]
SIZE = 96
MARGIN = 50
GAP = 80
LINE_H = int(SIZE * 1.5)
BG, LABEL = (255, 252, 247), (140, 140, 140)


def main():
    font = ImageFont.truetype(str(REGULAR), SIZE, layout_engine=ImageFont.Layout.RAQM)
    off, on = ["-kern"], []
    col = max(int(font.getlength(t, features=off)) for t, _ in LINES)
    col = max(col, max(int(font.getlength(t)) for t, _ in LINES))
    width = 2 * MARGIN + 2 * col + GAP
    head = 50
    height = 2 * MARGIN + head + len(LINES) * LINE_H
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    label_font = ImageFont.load_default(size=18)
    x2 = MARGIN + col + GAP
    draw.text((MARGIN, MARGIN), "without kerning", fill=LABEL, font=label_font)
    draw.text((x2, MARGIN), "with kerning", fill=LABEL, font=label_font)

    y = MARGIN + head
    for text, colour in LINES:
        y += int(SIZE * 0.95)
        draw.text((MARGIN, y), text, font=font, fill=colour, anchor="ls", features=off)
        draw.text((x2, y), text, font=font, fill=colour, anchor="ls", features=on)
        y += LINE_H - int(SIZE * 0.95)
    img.save(OUT, optimize=True)
    print("wrote", OUT.relative_to(ROOT), img.size)


if __name__ == "__main__":
    main()
