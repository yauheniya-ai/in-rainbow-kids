#!/usr/bin/env python3
"""Create / refresh the UFO sources of In Rainbow Kids.

The editable sources are ``sources/*.ufo``.  They were created from the first
supplied binaries (``sources/legacy/*.ttf``: A-Z, a-z, 0-9, German umlauts) and
extended with

* punctuation, symbols and mathematical operators, special letters (AE, OE,
  eth, thorn ...) and accent marks designed in ``glyph_designs.py``;
* letters that are a supplied letter plus extra strokes (stroked D, H, L, O ...);
* precomposed accented letters, built from the letter plus a combining mark.
  Letters carry ``top`` / ``bottom`` / ``ogonek`` anchors and the marks carry
  the matching ``_top`` / ``_bottom`` / ``_ogonek`` anchors, so fontmake also
  generates GPOS mark positioning for any other letter + mark sequence.

Running this script rebuilds the UFOs from scratch.  Once you start editing the
UFOs by hand in a font editor, do NOT run it again - it would overwrite your
edits.

    python sources/scripts/make_sources.py
"""

import copy
import math
import shutil
import unicodedata
from pathlib import Path

import pathops
import ufoLib2
from fontTools.agl import UV2AGL
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

import overshoot
from glyph_designs import (
    BOTTOM_OFFSET,
    COMBINING,
    COMMA_OFFSET,
    EXTRAS,
    MARK_KIND,
    MARKS_DESIGN,
    NAMES,
    TOP_OFFSET,
    TOP_REF,
    Glyph,
    arc_pts,
    design,
    legacy_redesigns,
    tracing_redesigns,
    line,
)

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "sources"
LEGACY = SOURCE / "legacy"

STROKE = 54          # pen width of the Regular style (matches existing glyphs)
DOT_R = 41           # filled punctuation dot radius (matches the 'i' dot)
TRACE_R = 18         # Tracing dot radius (matches existing glyphs)
TRACE_STEP = 93.75   # Tracing dot spacing (matches existing glyphs)
SB = 70              # left and right side bearing of every glyph
MARK_MARGIN = 30     # minimum space left and right of accents on composites

ASCENDER, DESCENDER = 1000, -350  # tall enough for accents on capitals

# Mathematical operators share one advance width and are centred in it
MATH = {0x2B, 0x3C, 0x3D, 0x3E, 0xB1, 0xD7, 0xF7, 0x2212, 0x2260, 0x2264, 0x2265}
MATH_WIDTH = 494

# Precomposed letters = letter + one combining mark (all of GF Latin Core)
COMPOSITES = (
    "ÀÁÂÃÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÙÚÛÝàáâãåçèéêëìíîïñòóôõùúûýÿĀāĂăĄąĆćĊċČčĎďĒēĖėĘęĚěĞğĠġĢģĪīĮįİ"
    "ĶķĹĺĻļĽľŃńŅņŇňŐőŔŕŘřŚśŞşŠšŤťŪūŮůŰűŲųŴŵŶŷŸŹźŻżŽžȘșȚțẀẁẂẃẄẅỲỳ"
)

REPO_URL = "https://github.com/yauheniya-ai/in-rainbow-kids"
COPYRIGHT = f"Copyright 2026 The In Rainbow Kids Project Authors ({REPO_URL})"
LICENSE = (
    "This Font Software is licensed under the SIL Open Font License, "
    "Version 1.1. This license is available with a FAQ at: "
    "https://openfontlicense.org"
)

STYLES = {  # Regular first: it determines the advance widths of both styles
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

# Pair kerning. Every glyph has the same 70 unit side bearings, which is too
# loose where the left letter is open on the right below its top stroke:
# the T bar and the arm of the r overhang the space under them.
# (left letters, right letters, kern value); letters stand for the base letter
# and all its accented forms.
KERN = (
    # capitals and f whose bar / arms overhang the letter that follows
    ("T", "aceogsdq", -150),
    ("T", "mnprzuvwxyij", -140),
    ("Y", "aceogsdq", -160),
    ("Y", "mnprzuvwxy", -120),
    ("V", "aceogsdq", -105),
    ("V", "mnprzuvwxyz", -55),
    ("W", "aceogsdq", -80),
    ("W", "mnprzuvwxyz", -40),
    ("F", "aceogsdq", -55),
    ("F", "mnprzuvwxyz", -20),
    ("P", "aceogdq", -70),
    ("f", "aceogq", -90),
    ("f", "mnprsuvwxyz", -30),
    # lowercase with a raised arm or diagonals
    ("r", "aceogdq", -60),
    ("r", "mnprsuvwxyz", -10),
    ("vwy", "aceogsdq", -30),
)

# glyph names of marks that exist only to build other glyphs
HELPERS = {
    "dieresis.narrow": "dieresiscomb.narrow",
    "turnedcomma": "commaturnedabovecomb",
    "caron.alt": "caroncomb.alt",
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
    for pc in g.pieces:
        pts, closed = pc[0], pc[1]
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
    for x, y, r in g.discs:
        paths.append(_polygon(x + dx, y, r, 48))
    return _union(paths)


def _sample(pts, closed, n=None):
    pts = _dedupe(pts)
    if closed:
        pts = pts + [pts[0]]
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    if n is None:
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


def tracing_centres(g, dx, existing=()):
    """Dot centres of a Tracing glyph; ``existing`` are dots already present."""
    centres = [(x + dx, ty) for x, _, ty in g.dots]
    for x, y, _ in g.discs:  # a solid disc becomes a centre dot and a ring of 6
        centres.append((x + dx, y))
        centres += [
            (x + dx + 55 * math.cos(math.radians(60 * k)), y + 55 * math.sin(math.radians(60 * k)))
            for k in range(6)
        ]
    existing = list(existing)
    for pc in g.pieces:
        pts, closed = pc[0], pc[1]
        n = pc[2] if len(pc) > 2 else None
        for x, y in _sample([(x + dx, y) for x, y in pts], closed, n):
            if all(math.hypot(x - cx, y - cy) > g.mind for cx, cy in centres + existing):
                centres.append((x, y))
    return centres


def tracing_outline(g, dx, existing=()):
    return _union([_polygon(x, y, TRACE_R, 16) for x, y in tracing_centres(g, dx, existing)])


class _CubicPen(BasePen):
    """Forward everything to ``target`` with quadratic curves as cubics
    (UFO sources use cubic curves; ufo2ft converts back to quadratic)."""

    def __init__(self, target):
        super().__init__(None)
        self.target = target
        self._cur = None

    @staticmethod
    def _r(pt):
        return (int(round(pt[0])), int(round(pt[1])))

    def _moveTo(self, pt):
        self._cur = pt = self._r(pt)
        self.target.moveTo(pt)

    def _lineTo(self, pt):
        pt = self._r(pt)
        if pt == self._cur:  # drop zero-length segments
            return
        self._cur = pt
        self.target.lineTo(pt)

    def _curveToOne(self, p1, p2, p3):
        p1, p2, p3 = self._r(p1), self._r(p2), self._r(p3)
        self._cur = p3
        self.target.curveTo(p1, p2, p3)

    def _closePath(self):
        self.target.closePath()

    def _endPath(self):
        self.target.endPath()


def draw(path, glyph, dx=0, dy=0):
    path.convertConicsToQuads()
    pen = glyph.getPen()
    if dx or dy:
        pen = TransformPen(pen, (1, 0, 0, 1, dx, dy))
    path.draw(_CubicPen(pen))


class _PathBuilder(BasePen):
    """Collect a glyph outline into a pathops.Path."""

    def __init__(self, glyphSet=None):
        super().__init__(glyphSet)
        self.path = pathops.Path()

    def _moveTo(self, pt):
        self.path.moveTo(*pt)

    def _lineTo(self, pt):
        self.path.lineTo(*pt)

    def _curveToOne(self, p1, p2, p3):
        self.path.cubicTo(*p1, *p2, *p3)

    def _qCurveToOne(self, p1, p2):
        self.path.quadTo(*p1, *p2)

    def _closePath(self):
        self.path.close()

    def _endPath(self):
        self.path.close()


def glyph_path(glyph, font=None):
    builder = _PathBuilder(font)
    glyph.draw(builder)
    return builder.path


def contour_centres(glyph):
    """Centres of the dots of a Tracing glyph (every contour is one dot)."""
    out = []
    for c in glyph.contours:
        xs = [p.x for p in c.points]
        ys = [p.y for p in c.points]
        out.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
    return out


# ----------------------------------------------------------- redesigned glyphs
HOOK_R = 135  # radius of the descender hook of 'g'


def redesign_g(style, font):
    """'g' = the single-storey bowl and straight stem of 'a' (as in 'q'),
    continued below the baseline into a descender hook."""
    a, g = font["a"], font["g"]
    pen = STROKE / 2 if style == "Regular" else TRACE_R
    x_stem = glyph_path(a).bounds[2] - pen
    hook = arc_pts(x_stem - HOOK_R, -90, HOOK_R, HOOK_R, 0, -160, step=2.0)
    if style == "Regular":
        tail = Glyph([([(x_stem, 0), (x_stem, -90)] + hook[1:], False)])
        outline = _union([glyph_path(a), regular_outline(tail, 0)])
    else:
        dots = _sample(hook, False)
        outline = _union([glyph_path(a)] + [_polygon(x, y, TRACE_R, 16) for x, y in dots])
    g.clearContours()
    draw(outline, g)


def redesign_k(style, font):
    """'k' with one straight stem; both arms start on a stem node, so the
    stem keeps a perfectly regular rhythm (no extra junction dot)."""
    k = font["k"]
    pen = STROKE / 2 if style == "Regular" else TRACE_R
    xs = glyph_path(font["l"]).bounds[0] + pen   # stem centre-line
    xt = k.width - xs                 # arm tips, same margin as the stem
    join = 750 / 8 * 2                # stem node 2 (y = 187.5)
    shape = Glyph([
        line(xs, 0, xs, 750),
        line(xs, join, xt, 450),
        line(xs, join, xt, 0),
    ])
    outline = regular_outline(shape, 0) if style == "Regular" else tracing_outline(shape, 0)
    k.clearContours()
    draw(outline, k)


# ------------------------------------------------------------------ sources
def redesign_legacy(style, font):
    """Redraw A, 4 and 7 (and the Tracing X) from centre-lines so that bars,
    stems and diagonals meet on shared dots of one regular lattice, with the
    same side bearings as the other capitals (advance widths unchanged)."""
    shapes = dict(legacy_redesigns())
    if style != "Regular":
        shapes.update(tracing_redesigns())
    for cp, shape in shapes.items():
        gl = font[glyph_name(cp)]
        if style == "Regular":
            outline = regular_outline(shape, 0)
        else:
            outline = tracing_outline(shape, 0)
        gl.clearContours()
        draw(outline, gl)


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
    i.ascender, i.descender = ASCENDER, DESCENDER
    i.xHeight, i.capHeight = 450, 750
    i.italicAngle = 0
    i.versionMajor, i.versionMinor = 1, 2
    i.copyright = COPYRIGHT
    i.openTypeNameDesigner = "Yauheniya Varabyova"
    i.openTypeNameDescription = (
        "Educational typeface family for learning, reading and handwriting practice."
    )
    i.openTypeNameLicense = LICENSE
    i.openTypeNameLicenseURL = "https://openfontlicense.org"
    i.openTypeNameVersion = "Version 1.002"
    i.openTypeHeadCreated = "2026/12/19 00:00:00"
    i.openTypeHheaAscender, i.openTypeHheaDescender, i.openTypeHheaLineGap = ASCENDER, DESCENDER, 0
    i.openTypeOS2TypoAscender, i.openTypeOS2TypoDescender, i.openTypeOS2TypoLineGap = (
        ASCENDER, DESCENDER, 0,
    )
    i.openTypeOS2WinAscent, i.openTypeOS2WinDescent = ASCENDER, -DESCENDER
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


def mark_glyph_name(mark):
    """Glyph name of a mark design (combining mark, or helper glyph)."""
    if mark in HELPERS:
        return HELPERS[mark]
    for cp, name in COMBINING.items():
        if name == mark:
            return glyph_name(cp)
    raise KeyError(mark)


def bottom_offset(style, mark):
    return COMMA_OFFSET if mark == "commaaccent" else BOTTOM_OFFSET[style]


def add_dotless(font, src, name, cp):
    """A copy of ``src`` without its dot (the contour above y = 500)."""
    s = font[src]
    gl = font.newGlyph(name)
    gl.width = s.width
    gl.unicodes = [cp]
    for c in s.contours:
        if min(p.y for p in c.points) > 500:
            continue
        gl.appendContour(copy.deepcopy(c))


def add_extra(style, font, cp, base, extra, shared):
    """Supplied letter ``base`` plus the strokes of ``extra``."""
    b = font[base]
    gl = font.newGlyph(glyph_name(cp))
    gl.unicodes = [cp]
    if style == "Regular":
        outline = _union([glyph_path(b), regular_outline(extra, 0)])
        xmin, _, xmax, _ = outline.bounds
        shift = max(0, SB - xmin)
        shared[cp] = (shift, int(round(max(b.width + shift, xmax + shift + SB))))
    else:
        add = tracing_outline(extra, 0, existing=contour_centres(b))
        outline = _union([glyph_path(b), add])
    shift, gl.width = shared[cp]
    draw(outline, gl, dx=shift)


def add_anchors(style, font):
    """top / bottom (/ ogonek) anchors on every letter."""
    off = BOTTOM_OFFSET[style]
    for gl in font:
        if not gl.unicodes or (
            unicodedata.category(chr(gl.unicodes[0])) not in ("Lu", "Ll")
            and gl.unicodes[0] != 0x25CC
        ):
            continue
        if not gl.contours:
            continue
        xmin, ymin, xmax, ymax = glyph_path(gl).bounds
        cx = (xmin + xmax) / 2
        top_cl = 750 if ymax > 620 else 450
        bot_cl = -225 if ymin < -100 else 0
        gl.appendAnchor({"name": "top", "x": cx, "y": top_cl + TOP_OFFSET})
        gl.appendAnchor({"name": "bottom", "x": cx, "y": bot_cl - off})
        if chr(gl.unicodes[0]) in "AaEeIiUuı\u25cc":
            x_og = cx if chr(gl.unicodes[0]) in "Iiı\u25cc" else xmax - STROKE / 2
            gl.appendAnchor({"name": "ogonek", "x": x_og, "y": bot_cl - off})


def add_marks(style, font):
    """Combining marks (zero width) and the helper marks."""
    off = BOTTOM_OFFSET[style]
    todo = [(m, glyph_name(cp), cp) for cp, m in COMBINING.items()]
    todo += [(m, n, None) for m, n in HELPERS.items()]
    for mark, name, cp in todo:
        shape = MARKS_DESIGN[mark]
        kind = MARK_KIND.get(mark)
        gl = font.newGlyph(name)
        gl.width = 0
        if cp is not None:
            gl.unicodes = [cp]
        outline = regular_outline(shape, 0) if style == "Regular" else tracing_outline(shape, 0)
        if kind == "top":
            draw(outline, gl, dy=TOP_REF)
            if cp is not None:
                gl.appendAnchor({"name": "_top", "x": 0, "y": TOP_REF})
        elif kind in ("bottom", "ogonek"):
            draw(outline, gl, dy=-bottom_offset(style, mark))
            if cp is not None:
                gl.appendAnchor({"name": "_" + kind, "x": 0, "y": -off})
        else:  # helper placed explicitly
            draw(outline, gl)
    return [n for _, n, _ in todo]


def kern_feature(font):
    """GPOS kern feature from KERN; a letter stands for itself and its
    precomposed accented forms."""
    def forms(letters):
        found = []
        for name in font.keys():
            uni = font[name].unicodes
            if not uni:
                continue
            decomposed = unicodedata.normalize("NFD", chr(uni[0]))
            if decomposed[0] in letters:
                found.append((uni[0], name))
        return [n for _, n in sorted(found)]

    lines = []
    for i, (left, right, value) in enumerate(KERN):
        lines.append(f"    @K{i}_L = [{' '.join(forms(left))}];")
        lines.append(f"    @K{i}_R = [{' '.join(forms(right))}];")
    pairs = [f"    pos @K{i}_L @K{i}_R {v};" for i, (_, _, v) in enumerate(KERN)]
    return "feature kern {\n" + "\n".join(lines + pairs) + "\n} kern;\n"


def composite_spec(cp):
    """(base glyph, mark design) of a precomposed letter."""

    base_cp, mark_cp = (int(x, 16) for x in unicodedata.decomposition(chr(cp)).split())
    base, mark = chr(base_cp), COMBINING[mark_cp]
    base_name = glyph_name(base_cp)
    if base == "i" and mark_cp != 0x0328:  # i + ogonek keeps its dot
        base_name = glyph_name(0x131)
    if mark == "caron" and base in "ldtL":
        mark = "caron.alt"
    elif mark == "cedilla" and base in "GgKkLlNn":
        mark = "turnedcomma" if base == "g" else "commaaccent"
    elif mark == "dieresis" and base in "Ii":
        mark = "dieresis.narrow"
    return base_name, mark


# x of the stem next to which the apostrophe-like caron of l d t L is placed
CARON_ALT_STEM = {"l": 97, "L": 97, "d": 427, "t": 187}


def add_composite(style, font, cp, shared):
    base_name, mark = composite_spec(cp)
    base, mark_glyph = font[base_name], font[mark_glyph_name(mark)]
    off = BOTTOM_OFFSET[style]
    letter = chr(cp)
    base_ch = chr(int(unicodedata.decomposition(letter).split()[0], 16))
    if mark == "caron.alt":
        top_cl = 660 if base_ch == "t" else 750
        dx, dy = CARON_ALT_STEM[base_ch] + 95, top_cl - 95
    else:
        kind = MARK_KIND[mark]
        anchor = {a.name: a for a in base.anchors}[kind]
        if kind == "top":
            dx, dy = anchor.x, anchor.y - TOP_REF
        else:
            dx, dy = anchor.x, anchor.y + off
    gl = font.newGlyph(glyph_name(cp))
    gl.unicodes = [cp]
    if style == "Regular":
        bb = glyph_path(base).bounds
        mb = glyph_path(mark_glyph).bounds
        xmin = min(bb[0], mb[0] + dx)
        xmax = max(bb[2], mb[2] + dx)
        shift = max(0, MARK_MARGIN - xmin)
        shared[cp] = (
            shift,
            int(round(max(base.width + shift, xmax + shift + MARK_MARGIN))),
        )
    shift, gl.width = shared[cp]
    gl.components.append(ufoLib2.objects.Component(base_name, (1, 0, 0, 1, shift, 0)))
    gl.components.append(ufoLib2.objects.Component(mark_glyph.name, (1, 0, 0, 1, dx + shift, dy)))


def build(style, spec, designs, metrics, shared):
    tt = TTFont(LEGACY / spec["legacy"])
    glyf = tt["glyf"]
    cmap = {gn: cp for cp, gn in tt.getBestCmap().items()}

    font = ufoLib2.Font()
    font_info(font, spec["family"])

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

    # 1b. letters redrawn from centre-lines
    redesign_g(style, font)
    redesign_k(style, font)
    redesign_legacy(style, font)
    # curves and apexes reach past the flat letters; done before any glyph is
    # derived from these, so that the derived ones inherit it
    for ch, bumps in overshoot.LETTERS.items():
        overshoot.apply(style, font[glyph_name(ord(ch))], bumps)

    # 1c. dotless i and j, capital sharp s (same shape as the supplied sharp s)
    add_dotless(font, "i", glyph_name(0x131), 0x131)
    add_dotless(font, "j", glyph_name(0x237), 0x237)
    ss = font.newGlyph(glyph_name(0x1E9E))
    ss.unicodes = [0x1E9E]
    ss.width = font["germandbls"].width
    ss.components.append(ufoLib2.objects.Component("germandbls"))

    # 2. generated glyphs
    for cp in sorted(designs):
        name = glyph_name(cp)
        dx, adv = metrics[cp]
        gl = font.newGlyph(name)
        gl.width = adv
        gl.unicodes = [cp]
        g = designs[cp]
        draw(regular_outline(g, dx) if style == "Regular" else tracing_outline(g, dx, ()), gl)
        overshoot.apply(style, gl, overshoot.DESIGNS.get(chr(cp), []), dx)

    # 3. supplied letters plus extra strokes (stroked D, H, L, O ...)
    for cp, (base, extra) in sorted(EXTRAS.items()):
        add_extra(style, font, cp, base, extra, shared)

    # 4. no-break space
    nb = font.newGlyph(glyph_name(0xA0))
    nb.width = font["space"].width
    nb.unicodes = [0xA0]

    # 5. anchors, marks, precomposed letters
    add_anchors(style, font)
    mark_names = add_marks(style, font)
    for ch in COMPOSITES:
        add_composite(style, font, ord(ch), shared)
    # i-ogonek without its dot, for accents above it
    io = font[glyph_name(0x12F)]
    nd = font.newGlyph("iogonek.dotless")
    nd.width = io.width
    for comp in io.components:
        name = glyph_name(0x131) if comp.baseGlyph == "i" else comp.baseGlyph
        nd.components.append(ufoLib2.objects.Component(name, comp.transformation))

    names = [n for n in font.keys() if n != ".notdef"]
    uni = lambda n: (font[n].unicodes or [0x10FFFF])[0]
    final = [".notdef"] + sorted(names, key=lambda n: (uni(n), n))
    font.lib["public.glyphOrder"] = final
    font.lib["public.skipExportGlyphs"] = sorted(HELPERS.values())
    top_marks = [glyph_name(cp) for cp, m in COMBINING.items() if MARK_KIND[m] == "top"]
    font.lib["public.openTypeCategories"] = {
        n: ("mark" if n in mark_names and n not in HELPERS.values() else "base")
        for n in final
        if n != ".notdef" and n not in HELPERS.values()
    }
    # use the dotless forms when an accent goes on top of i or j
    font.features.text = (
        f"@TopMarks = [{' '.join(top_marks)}];\n"
        "feature ccmp {\n"
        f"    sub i' @TopMarks by {glyph_name(0x131)};\n"
        f"    sub j' @TopMarks by {glyph_name(0x237)};\n"
        f"    sub {glyph_name(0x12F)}' @TopMarks by iogonek.dotless;\n"
        "} ccmp;\n"
    ) + kern_feature(font)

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
    shared = {}
    for style, spec in STYLES.items():
        build(style, spec, designs, metrics, shared)


if __name__ == "__main__":
    main()
