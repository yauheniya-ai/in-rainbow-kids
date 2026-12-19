#!/usr/bin/env python3
"""Create / refresh the UFO sources of InRainbowKids.

The editable sources are ``source/*.ufo``.  They were created from the first
supplied binaries (``source/legacy/*.ttf``: A-Z, a-z, 0-9, German umlauts) and
extended with punctuation, symbols and mathematical operators designed in
``glyph_designs.py``.

Running this script rebuilds the UFOs from scratch (legacy glyphs + generated
glyphs).  Once you start editing the UFOs by hand in a font editor, do NOT run
it again - it would overwrite your edits.

    python source/scripts/make_sources.py
"""

import math
import shutil
from pathlib import Path

import pathops
import ufoLib2
from fontTools.agl import UV2AGL
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

from glyph_designs import NAMES, design

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "source"
LEGACY = SOURCE / "legacy"

STROKE = 54          # pen width of the Regular style (matches existing glyphs)
DOT_R = 41           # filled punctuation dot radius (matches the 'i' dot)
TRACE_R = 18         # Tracing dot radius (matches existing glyphs)
TRACE_STEP = 93.75   # Tracing dot spacing (matches existing glyphs)
SB = 70              # left and right side bearing of every glyph

# Mathematical operators share one advance width and are centred in it
MATH = {0x2B, 0x3C, 0x3D, 0x3E, 0xB1, 0xD7, 0xF7, 0x2212, 0x2260, 0x2264, 0x2265}
MATH_WIDTH = 494

REPO_URL = "https://github.com/yauheniya-ai/in-rainbow-kids"
COPYRIGHT = f"Copyright 2026 The In Rainbow Kids Project Authors ({REPO_URL})"
LICENSE = (
    "This Font Software is licensed under the SIL Open Font License, "
    "Version 1.1. This license is available with a FAQ at: "
    "https://openfontlicense.org"
)

STYLES = {
    "Regular": dict(
        family="In Rainbow Kids",
        legacy="InRainbowKids-Regular.ttf",
        ufo="InRainbowKids-Regular.ufo",
    ),
    "Tracing": dict(
        family="In Rainbow Kids Tracing",
        legacy="InRainbowKids-Tracing.ttf",
        ufo="InRainbowKidsTracing-Regular.ufo",
    ),
}


# ----------------------------------------------------------------- geometry
def _dedupe(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.01:
            out.append(p)
    return out


def _polygon(cx, cy, r, n):
    p = pathops.Path()
    for i in range(n):
        a = 2 * math.pi * i / n
        pt = (cx + r * math.cos(a), cy + r * math.sin(a))
        (p.moveTo if i == 0 else p.lineTo)(*pt)
    p.close()
    return p


def _union(paths):
    acc = pathops.Path()
    for p in paths:
        acc = pathops.op(acc, p, pathops.PathOp.UNION)
    return acc


def regular_outline(g, dx):
    paths = []
    for pts, closed in g.pieces:
        pts = _dedupe([(x + dx, y) for x, y in pts])
        p = pathops.Path()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        if closed:
            p.close()
        p.stroke(STROKE, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        p.convertConicsToQuads()
        paths.append(p)
    for x, y, _ in g.dots:
        paths.append(_polygon(x + dx, y, DOT_R, 40))
    return _union(paths)


def _sample(pts, closed):
    pts = _dedupe(pts)
    if closed:
        pts = pts + [pts[0]]
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    n = max(3, round(total / TRACE_STEP)) if closed else max(1, round(total / TRACE_STEP))
    targets = [total * i / n for i in range(n if closed else n + 1)]
    out, acc, k = [], 0.0, 0
    for t in targets:
        while k < len(seg) - 1 and acc + seg[k] < t:
            acc += seg[k]
            k += 1
        f = 0 if seg[k] == 0 else min(1.0, max(0.0, (t - acc) / seg[k]))
        out.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f,
                    pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f))
    return out


def tracing_outline(g, dx):
    centres = [(x + dx, ty) for x, _, ty in g.dots]
    for pts, closed in g.pieces:
        for x, y in _sample([(x + dx, y) for x, y in pts], closed):
            if all(math.hypot(x - cx, y - cy) > 20 for cx, cy in centres):
                centres.append((x, y))
    return _union([_polygon(x, y, TRACE_R, 16) for x, y in centres])


class _CubicPen(BasePen):
    """Forward everything to ``target`` with quadratic curves as cubics
    (UFO sources use cubic curves; ufo2ft converts back to quadratic)."""

    def __init__(self, target):
        super().__init__(None)
        self.target = target

    def _moveTo(self, pt):
        self.target.moveTo(pt)

    def _lineTo(self, pt):
        self.target.lineTo(pt)

    def _curveToOne(self, p1, p2, p3):
        self.target.curveTo(p1, p2, p3)

    def _closePath(self):
        self.target.closePath()

    def _endPath(self):
        self.target.endPath()


def draw(path, glyph):
    path.convertConicsToQuads()
    path.draw(_CubicPen(glyph.getPen()))


# ------------------------------------------------------------------ sources
def snap_axis_lines(glyph):
    """The supplied outlines contain segments that are off the vertical or
    horizontal by 1 unit; snap them so stems are exactly straight."""
    for contour in glyph.contours:
        pts = contour.points
        for _ in range(3):
            for i, a in enumerate(pts):
                b = pts[(i + 1) % len(pts)]
                dx, dy = b.x - a.x, b.y - a.y
                if 0 < abs(dx) <= 2 and abs(dy) > 20:
                    b.x = a.x
                elif 0 < abs(dy) <= 2 and abs(dx) > 20:
                    b.y = a.y


def font_info(font, family):
    i = font.info
    i.familyName = family
    i.styleName = "Regular"
    i.unitsPerEm = 1000
    i.ascender, i.descender = 950, -350
    i.xHeight, i.capHeight = 450, 750
    i.italicAngle = 0
    i.versionMajor, i.versionMinor = 1, 0
    i.copyright = COPYRIGHT
    i.openTypeNameDesigner = "Yauheniya Varabyova"
    i.openTypeNameDescription = (
        "Educational typeface family for learning, reading and handwriting practice."
    )
    i.openTypeNameLicense = LICENSE
    i.openTypeNameLicenseURL = "https://openfontlicense.org"
    i.openTypeNameVersion = "Version 1.000"
    i.openTypeHeadCreated = "2026/12/19 00:00:00"
    i.openTypeHheaAscender, i.openTypeHheaDescender, i.openTypeHheaLineGap = 950, -350, 0
    i.openTypeOS2TypoAscender, i.openTypeOS2TypoDescender, i.openTypeOS2TypoLineGap = 950, -350, 0
    i.openTypeOS2WinAscent, i.openTypeOS2WinDescent = 950, 350
    i.openTypeOS2Selection = [7]  # USE_TYPO_METRICS
    i.openTypeOS2WeightClass = 400
    i.openTypeOS2WidthClass = 5
    i.openTypeOS2VendorID = "NONE"
    i.openTypeOS2Type = []  # installable embedding
    i.openTypeGaspRangeRecords = [
        {"rangeMaxPPEM": 65535, "rangeGaspBehavior": [0, 1, 2, 3]}
    ]
    i.postscriptUnderlinePosition = -100
    i.postscriptUnderlineThickness = 50


def glyph_name(cp):
    return NAMES.get(cp) or UV2AGL.get(cp) or f"uni{cp:04X}"


def build(style, spec, designs, metrics):
    tt = TTFont(LEGACY / spec["legacy"])
    glyf = tt["glyf"]
    cmap = {gn: cp for cp, gn in tt.getBestCmap().items()}

    font = ufoLib2.Font()
    font_info(font, spec["family"])

    order = [".notdef"]
    # 1. legacy glyphs (raw outline coordinates; the old hmtx lsb values were
    #    inconsistent with the outlines, the advance widths are correct)
    for old in tt.getGlyphOrder():
        cp = cmap.get(old)
        name = ".notdef" if old == ".notdef" else glyph_name(cp)
        gl = font.newGlyph(name)
        gl.width = tt["hmtx"][old][0]
        if cp is not None:
            gl.unicodes = [cp]
        glyf[old].draw(gl.getPen(), glyf)
        snap_axis_lines(gl)
        if name != ".notdef":
            order.append(name)

    # 2. generated glyphs
    for cp in sorted(designs):
        name = glyph_name(cp)
        dx, adv = metrics[cp]
        gl = font.newGlyph(name)
        gl.width = adv
        gl.unicodes = [cp]
        g = designs[cp]
        draw(regular_outline(g, dx) if style == "Regular" else tracing_outline(g, dx), gl)
        order.append(name)

    # 3. no-break space
    nb = font.newGlyph(glyph_name(0xA0))
    nb.width = font["space"].width
    nb.unicodes = [0xA0]
    order.append(nb.name)

    rank = {n: i for i, n in enumerate(order)}
    uni = lambda n: (font[n].unicodes or [0x10FFFF])[0]
    final = [".notdef"] + sorted((n for n in order if n != ".notdef"), key=uni)
    font.lib["public.glyphOrder"] = final

    out = SOURCE / spec["ufo"]
    if out.exists():
        shutil.rmtree(out)
    font.save(out)
    print("wrote", out.relative_to(ROOT), len(final), "glyphs")


def main():
    designs = design()
    metrics = {}
    for cp, g in designs.items():
        xmin, _, xmax, _ = regular_outline(g, 0).bounds
        if cp in MATH:
            dx = (MATH_WIDTH - (xmax - xmin)) / 2.0 - xmin
            metrics[cp] = (dx, MATH_WIDTH)
        else:
            dx = SB - xmin
            metrics[cp] = (dx, int(round(xmax + dx + SB)))
    for style, spec in STYLES.items():
        build(style, spec, designs, metrics)


if __name__ == "__main__":
    main()
