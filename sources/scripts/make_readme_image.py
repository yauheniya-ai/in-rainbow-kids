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
PAD = 14  # minimum top and bottom margin
GAP = 6  # space between rows
BG = (255, 252, 247)
RED, ORANGE, YELLOW, GREEN = "#ef4444", "#f97316", "#eab308", "#22c55e"
SKY, BLUE, VIOLET = "#38bdf8", "#1d4ed8", "#8b5cf6"
SCALE = 2  # draw at 2x and downsample for smooth edges

NUMBERS = "0123456789 + − × ÷ = < > %"
SPECIALS = "ÄÖÜäöüß éàçñ øæœł €&@?!"


def fit(path, text, width):
    """Largest font size at which ``text`` fits in ``width`` pixels."""
    size = 400
    font = ImageFont.truetype(str(path), size)
    return size * width / font.getlength(text)


def main():
    img = Image.new("RGB", (W * SCALE, H * SCALE), BG)
    draw = ImageDraw.Draw(img)

    rows = [
        (REGULAR, "In Rainbow Kids", RED),
        (TRACING, "In Rainbow Kids", ORANGE),
        (REGULAR, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", YELLOW),
        (TRACING, "abcdefghijklmnopqrstuvwxyz", GREEN),
        (REGULAR, NUMBERS, SKY),
        (TRACING, NUMBERS, BLUE),
        (REGULAR, SPECIALS, VIOLET),
        (TRACING, SPECIALS, RED),
    ]
    # Every row has the same width, as wide as the image height allows.
    unit = [fit(path, text, 1) for path, text, _ in rows]  # size per px width
    gaps = (len(rows) - 1) * GAP * SCALE
    room = (H - 2 * PAD) * SCALE - gaps
    width = min((W - 2 * MARGIN) * SCALE, room / (1.10 * sum(unit)))
    sizes = [u * width for u in unit]
    x = (W * SCALE - width) / 2

    y = (H * SCALE - sum(s * 1.10 for s in sizes) - gaps) / 2
    for (path, text, ink), size in zip(rows, sizes):
        font = ImageFont.truetype(str(path), size)
        y += size * 0.80  # cap height + accent room above the baseline
        draw.text((x, y), text, font=font, fill=ink, anchor="ls")
        y += size * 0.30 + GAP * SCALE  # descender room + gap

    img = img.resize((W, H), Image.LANCZOS)
    OUT.parent.mkdir(exist_ok=True)
    img.save(OUT, optimize=True)
    print("wrote", OUT.relative_to(ROOT), img.size, f"line width {width / SCALE:.0f}")


if __name__ == "__main__":
    main()
