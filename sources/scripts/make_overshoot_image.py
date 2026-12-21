#!/usr/bin/env python3
"""Render an overshoot example: seven lines in seven colours, each shown as in
release 1.0.1 (left, without overshoot) and as built now (right, with).

The guide lines mark where the ink of flat letters ends (baseline, x-height and
cap height).  Needs the git tag ``v1.0.1``.

    python sources/scripts/make_overshoot_image.py
"""

import io
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TTF = "fonts/ttf/InRainbowKids{}-Regular.ttf"
BEFORE_TAG = "v1.0.1"
OUT = ROOT / "documentation" / "test-overshoot.png"

# (style, text, colour)
LINES = [
    ("", "HOC", "#ef4444"),            # red-500
    ("", "EGS", "#f97316"),            # orange-500
    ("", "AVW", "#eab308"),            # yellow-500
    ("", "nozo", "#22c55e"),           # green-500
    ("", "zebu", "#38bdf8"),           # sky-400
    ("", "3805", "#1d4ed8"),           # blue-700
    ("Tracing", "OSAo", "#8b5cf6"),    # violet-500
]
SIZE = 220
MARGIN = 50
GAP = 100
LINE_H = int(SIZE * 1.3)
BG, LABEL, GUIDE = (255, 252, 247), (140, 140, 140), (170, 170, 170)
# ink edges of flat strokes (centre-line +- 27), in font units
GUIDES = (-27, 477, 777)
# no kerning, so that both columns differ in the outlines only
FEATURES = ["-kern"]


def before_font(style):
    data = subprocess.run(
        ["git", "show", f"{BEFORE_TAG}:{TTF.format(style)}"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    return ImageFont.truetype(io.BytesIO(data), SIZE)


def main():
    fonts = {
        style: (before_font(style), ImageFont.truetype(str(ROOT / TTF.format(style)), SIZE))
        for style, _, _ in LINES
    }
    col = max(
        int(f.getlength(t, features=FEATURES)) for s, t, _ in LINES for f in fonts[s]
    )
    width = 2 * MARGIN + 2 * col + GAP
    head = 50
    height = 2 * MARGIN + head + len(LINES) * LINE_H
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    label_font = ImageFont.load_default(size=24)
    columns = (MARGIN, MARGIN + col + GAP)
    draw.text((columns[0], MARGIN), "without overshoot", fill=LABEL, font=label_font)
    draw.text((columns[1], MARGIN), "with overshoot", fill=LABEL, font=label_font)

    base = MARGIN + head + int(SIZE * 0.95)
    for style, text, colour in LINES:
        for x, font in zip(columns, fonts[style]):
            for units in GUIDES:
                y = base - round(units * SIZE / 1000)
                draw.line([(x, y), (x + col, y)], fill=GUIDE)
            draw.text((x, base), text, font=font, fill=colour, anchor="ls", features=FEATURES)
        base += LINE_H
    img.save(OUT, optimize=True)
    print("wrote", OUT.relative_to(ROOT), img.size)


if __name__ == "__main__":
    main()
