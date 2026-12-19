#!/usr/bin/env python3
"""Build the InRainbowKids fonts from the UFO sources.

    python source/scripts/build.py

Outputs
    fonts/ttf/        static TTFs - the files to install and to submit to Google Fonts
    fonts/webfonts/   WOFF2 copies for self-hosted web use (optional)
"""

import subprocess
import sys
from pathlib import Path

from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "source"
TTF_DIR = ROOT / "fonts" / "ttf"
WEB_DIR = ROOT / "fonts" / "webfonts"

# NPUSHW 511; SCANCTRL; NPUSHB 4; SCANTYPE  (smart dropout control, the
# standard "prep" table of unhinted Google Fonts)
UNHINTED_PREP = bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D])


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
        font.save(path)

        font = TTFont(path)
        font.flavor = "woff2"
        font.save(WEB_DIR / (path.stem + ".woff2"))
        print("built", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
