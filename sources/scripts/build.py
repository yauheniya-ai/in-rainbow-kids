#!/usr/bin/env python3
"""Build the InRainbowKids fonts from the UFO sources.

    python sources/scripts/build.py

Outputs
    fonts/ttf/        static TTFs - the files to install and to submit to Google Fonts
    fonts/webfonts/   WOFF2 copies for self-hosted web use (optional)
"""

import subprocess
import sys
from pathlib import Path

import pathops
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "sources"
TTF_DIR = ROOT / "fonts" / "ttf"
WEB_DIR = ROOT / "fonts" / "webfonts"

# NPUSHW 511; SCANCTRL; NPUSHB 4; SCANTYPE  (smart dropout control, the
# standard "prep" table of unhinted Google Fonts)
UNHINTED_PREP = bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D])


def has_overlaps(glyph_set, name):
    """True if the contours of a glyph overlap (their summed signed area differs
    from the area of the merged outline)."""
    path = pathops.Path()
    glyph_set[name].draw(path.getPen(glyphSet=glyph_set))
    pen = AreaPen(glyph_set)
    glyph_set[name].draw(pen)
    merged = pathops.Path(path)
    merged.simplify(fix_winding=True)
    merged_pen = AreaPen()
    merged.draw(merged_pen)
    return abs(abs(pen.value) - abs(merged_pen.value)) > 2

def main():
    TTF_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    for old in list(TTF_DIR.glob("*.ttf")) + list(WEB_DIR.glob("*.woff2")):
        old.unlink()

    for ufo in sorted(SOURCE.glob("*.ufo")):
        subprocess.run(
            [sys.executable, "-m", "fontmake", "-u", str(ufo), "-o", "ttf",
             "--output-dir", str(TTF_DIR)],
            check=True,
        )

    for path in sorted(TTF_DIR.glob("*.ttf")):
        font = TTFont(path)
        prep = newTable("prep")
        prep.program = ttProgram.Program()
        prep.program.fromBytecode(UNHINTED_PREP)
        font["prep"] = prep
        meta = newTable("meta")
        meta.data = {"dlng": "Latn", "slng": "Latn"}
        font["meta"] = meta
        # glyphs whose contours or components still overlap (accent / ogonek /
        # cedilla joined to a letter) are flagged OVERLAP_SIMPLE / OVERLAP_COMPOUND
        # so rasterizers fill them with non-zero winding; the others stay unflagged
        glyf = font["glyf"]
        gs = font.getGlyphSet()
        for name in font.getGlyphOrder():
            g = glyf[name]
            if g.numberOfContours == 0 or not has_overlaps(gs, name):
                continue
            if g.isComposite():
                g.components[0].flags |= 0x400  # OVERLAP_COMPOUND
            else:
                g.flags[0] |= 0x40  # OVERLAP_SIMPLE
        font.save(path)

        font = TTFont(path)
        font.flavor = "woff2"
        font.save(WEB_DIR / (path.stem + ".woff2"))
        print("built", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
