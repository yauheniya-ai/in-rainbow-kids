"""Centre-line designs for the punctuation, symbol and operator glyphs.

Every glyph is described once, as centre-lines and dots, in font units
(1000 per em).  ``make_sources.py`` turns each description into

* Regular - the centre-lines stroked with a 54 unit round pen (same pen as
  the existing letters), and the dots as filled circles;
* Tracing - small dots sampled along the same centre-lines (same dot size and
  spacing as the existing letters).

Vertical reference lines (centre-line positions, ink extends 27 units beyond):

    baseline 0 | x-height 450 | cap-height 750 | descender -225
"""

import math

CAP = 750
XH = 450
BASE = 0
AX = 330  # vertical centre of mathematical operators
DASH = 300  # vertical position of hyphen and dashes

Point = tuple


class Glyph:
    """A glyph made of stroked pieces, filled dots and filled discs.

    pieces: list of (points, closed[, n]) - ``n`` optionally forces the number
            of intervals (dots = n, or n + 1 for open pieces) in Tracing
    dots:   list of (x, y_regular, y_tracing)
    discs:  list of (x, y, radius) - solid in Regular, a ring of dots in Tracing
    mind:   minimum distance between Tracing dots of different pieces
    """

    def __init__(self, pieces=None, dots=None, discs=None, mind=20):
        self.pieces = list(pieces or [])
        self.dots = list(dots or [])
        self.discs = list(discs or [])
        self.mind = mind

    def mapped(self, fn):
        g = Glyph(mind=self.mind)
        g.pieces = [([fn(*p) for p in pc[0]], *pc[1:]) for pc in self.pieces]
        g.dots = [(*fn(x, y), fn(x, ty)[1]) for x, y, ty in self.dots]
        g.discs = [(*fn(x, y), r) for x, y, r in self.discs]
        return g

    def merged(self, other, dx=0, dy=0):
        g = Glyph(self.pieces, self.dots, self.discs, self.mind)
        for pc in other.pieces:
            g.pieces.append(([(x + dx, y + dy) for x, y in pc[0]], *pc[1:]))
        for x, y, ty in other.dots:
            g.dots.append((x + dx, y + dy, ty + dy))
        for x, y, r in other.discs:
            g.discs.append((x + dx, y + dy, r))
        return g

    def shifted(self, dx=0, dy=0):
        return Glyph(mind=self.mind).merged(self, dx, dy)

    def points(self):
        pts = [p for pc in self.pieces for p in pc[0]]
        pts += [(x, y) for x, y, _ in self.dots]
        pts += [(x, y) for x, y, _ in self.discs]
        return pts


# ---------------------------------------------------------------- primitives
def _pc(pts, closed, n=None):
    return (pts, closed) if n is None else (pts, closed, n)


def P(*pts, n=None):
    """Open piece through the given points."""
    return _pc(list(pts), False, n)


def line(x0, y0, x1, y1, n=None):
    return _pc([(x0, y0), (x1, y1)], False, n)


def arc_pts(cx, cy, rx, ry, a0, a1, step=5.0):
    n = max(2, int(math.ceil(abs(a1 - a0) / step)) + 1)
    pts = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def arc(cx, cy, rx, ry, a0, a1, n=None):
    return _pc(arc_pts(cx, cy, rx, ry, a0, a1), False, n)


def ring(cx, cy, rx, ry=None, n=None):
    ry = rx if ry is None else ry
    return _pc(arc_pts(cx, cy, rx, ry, 0, 360 - 360 / 72, step=5.0), True, n)


def spline_pts(pts, samples=16):
    """Centripetal Catmull-Rom spline through pts (open)."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []

    def tj(ti, a, b):
        return ti + max(math.hypot(b[0] - a[0], b[1] - a[1]), 1e-6) ** 0.5

    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        for k in range(samples):
            t = t1 + (t2 - t1) * k / samples

            def lerp(a, b, ta, tb):
                if tb == ta:
                    return a
                w = (t - ta) / (tb - ta)
                return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)

            a1 = lerp(p0, p1, t0, t1)
            a2 = lerp(p1, p2, t1, t2)
            a3 = lerp(p2, p3, t2, t3)
            b1 = lerp(a1, a2, t0, t2)
            b2 = lerp(a2, a3, t1, t3)
            out.append(lerp(b1, b2, t1, t2))
    out.append(pts[-1])
    return out


def spline(*pts, n=None):
    return _pc(spline_pts(list(pts)), False, n)


def dot(x, y, ty=None):
    return (x, y, y if ty is None else ty)


def rot180(g, cx, cy):
    return g.mapped(lambda x, y: (2 * cx - x, 2 * cy - y))


def mirror_x(g):
    xs = [x for x, _ in g.points()]
    s = min(xs) + max(xs)
    return g.mapped(lambda x, y: (s - x, y))


# ------------------------------------------------------------ building blocks
def comma_shape(x, y):
    """Round dot with a short tail running down and to the left."""
    return Glyph([line(x, y, x - 45, y - 165)], [dot(x, y)])


def s_curve(cx, rx, ytop, ybot):
    ry = (ytop - ybot) / 4.0
    upper = arc_pts(cx, ytop - ry, rx, ry, 20, 270)
    lower = arc_pts(cx, ybot + ry, rx, ry, 90, -160)
    return (upper + lower[1:], False)


def chevron(x_tip, y, h, w, left=True):
    """'<' (tip on the left) or '>' (tip on the right) as two pieces."""
    if left:
        a, tip, b = (x_tip + w, y + h), (x_tip, y), (x_tip + w, y - h)
    else:
        a, tip, b = (x_tip - w, y + h), (x_tip, y), (x_tip - w, y - h)
    return [P(a, tip), P(tip, b)]


def _isect(p, q, r, s):
    """Intersection of segments pq and rs: (t, u, point) or None."""
    d1 = (q[0] - p[0], q[1] - p[1])
    d2 = (s[0] - r[0], s[1] - r[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9:
        return None
    t = ((r[0] - p[0]) * d2[1] - (r[1] - p[1]) * d2[0]) / den
    u = ((r[0] - p[0]) * d1[1] - (r[1] - p[1]) * d1[0]) / den
    if 0 <= t < 1 and 0 <= u < 1:
        return t, u, (p[0] + d1[0] * t, p[1] + d1[1] * t)
    return None


def split_crossings(pts):
    """Split a self-crossing polyline at its crossings, so that every crossing
    is the end of two pieces (and therefore one shared Tracing dot)."""
    cuts = []
    for i in range(len(pts) - 1):
        for j in range(i + 2, len(pts) - 1):
            r = _isect(pts[i], pts[i + 1], pts[j], pts[j + 1])
            if r:
                t, u, pt = r
                cuts += [(i + t, pt), (j + u, pt)]
    cuts.sort(key=lambda c: c[0])
    pieces, cur, last = [], [pts[0]], 0
    for pos, pt in cuts:
        k = int(pos)
        cur += pts[last + 1:k + 1]
        cur.append(pt)
        pieces.append(cur)
        cur, last = [pt], k
    cur += pts[last + 1:]
    pieces.append(cur)
    return [_pc(p, False) for p in pieces]


LATTICE = 93.75  # Tracing dot spacing
CL = 97  # centre-line of the left stem of every capital (side bearing 79 / 70)


def legacy_redesigns():
    """Centre-lines (final glyph coordinates, left stem at x = CL) of supplied
    glyphs whose dot lattice or spacing was irregular: {codepoint: Glyph}.
    Every crossing is a shared dot."""
    g = {}
    # A: legs on the 93.75 lattice, cross bar through the dots at y = 3 * 93.75
    yb = 3 * LATTICE
    xl, xr = CL + 225 * yb / 750, CL + 450 - 225 * yb / 750
    g[0x41] = Glyph([
        line(CL, 0, CL + 225, 750, n=8),
        line(CL + 225, 750, CL + 450, 0, n=8),
        line(xl, yb, xr, yb, n=3),
    ])
    # 4: bar and stem cross in one shared dot, all on the same lattice
    g[0x34] = Glyph([
        line(CL + 255, 750, CL, yb, n=6),
        line(CL, yb, CL + 390, yb, n=4),
        line(CL + 292.5, 0, CL + 292.5, 5 * LATTICE, n=5),
    ])
    # 7: the middle bar passes through the dot of the diagonal at y = 375
    g[0x37] = Glyph([
        line(CL, 750, CL + 375, 750, n=4),
        line(CL + 375, 750, CL + 120, 0, n=8),
        line(CL + 247.5 - 2 * LATTICE, 375, CL + 247.5 + LATTICE, 375, n=3),
    ])
    return g


def tracing_redesigns():
    """Tracing-only redesigns: {codepoint: Glyph}."""
    g = {}
    # X: both diagonals have 8 equal steps (y on the 93.75 lattice), so they
    # meet in one shared dot exactly in the middle of the glyph
    g[0x58] = Glyph([
        line(CL, 750, CL + 375, 0, n=8),
        line(CL + 375, 750, CL, 0, n=8),
    ])
    return g


# --------------------------------------------------------------------- glyphs
def design():
    """Return {codepoint: Glyph}."""
    g = {}

    # ASCII punctuation and symbols --------------------------------------
    g[0x21] = Glyph([line(0, CAP, 0, 215)], [dot(0, 14, 0)])  # !
    g[0x22] = Glyph([line(0, CAP, 0, 570), line(130, CAP, 130, 570)])  # "
    # '#': slanted stems on the dot lattice, the two bars cross them exactly
    # on stem dots (y = 2 and 5 lattice steps)
    slant = 60 / 750
    hb = []
    for y in (2 * LATTICE, 5 * LATTICE):
        xl = 110 + slant * y
        hb.append(line(xl - LATTICE, y, xl + 2 * LATTICE + LATTICE, y, n=4))
    g[0x23] = Glyph(  # #
        [line(110, 0, 170, CAP, n=8), line(297.5, 0, 357.5, CAP, n=8)] + hb,
        mind=45,
    )
    g[0x24] = Glyph(  # $
        [
            s_curve(165, 140, 680, 70),
            line(165, 680, 165, 790),
            line(165, 70, 165, -40),
        ]
    )
    g[0x25] = Glyph(  # %
        [ring(75, 675, 75), ring(425, 75, 75), line(440, CAP, 60, 0)]
    )
    amp = spline(
        (440, 0), (300, 190), (170, 380), (120, 500), (130, 640), (215, CAP),
        (300, 690), (290, 560), (220, 440), (140, 330), (60, 210), (75, 80),
        (180, 0), (300, 30), (390, 130), (440, 250),
    )
    # the crossings of the ampersand are shared dots (no crowded neighbours)
    g[0x26] = Glyph(split_crossings(amp[0]), mind=45)  # &
    g[0x27] = Glyph([line(0, CAP, 0, 570)])  # '
    paren = arc(140, 325, 140, 480, 105, 255)
    g[0x28] = Glyph([paren])  # (
    g[0x29] = mirror_x(g[0x28])  # )
    star = []
    for a in (90, 30, 150):
        r = 125
        dx, dy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        star += [line(0, 570, dx, 570 + dy), line(0, 570, -dx, 570 - dy)]
    g[0x2A] = Glyph(star)  # *
    g[0x2B] = Glyph(  # +
        [
            line(0, AX, 150, AX), line(150, AX, 300, AX),
            line(150, AX - 150, 150, AX), line(150, AX, 150, AX + 150),
        ]
    )
    g[0x2C] = comma_shape(0, 14)  # ,
    g[0x2C].dots = [dot(0, 14, 0)]
    g[0x2D] = Glyph([line(0, DASH, 170, DASH)])  # -
    g[0x2E] = Glyph(None, [dot(0, 14, 0)])  # .
    g[0x2F] = Glyph([line(0, -40, 280, 780)])  # /
    g[0x3A] = Glyph(None, [dot(0, 14, 0), dot(0, 436, 450)])  # :
    semi = comma_shape(0, 14)
    semi.dots = [dot(0, 14, 0), dot(0, 436, 450)]
    g[0x3B] = semi  # ;
    g[0x3C] = Glyph(chevron(0, AX, 140, 260, left=True))  # <
    g[0x3D] = Glyph([line(0, AX + 85, 300, AX + 85), line(0, AX - 85, 300, AX - 85)])  # =
    g[0x3E] = Glyph(chevron(260, AX, 140, 260, left=False))  # >
    g[0x3F] = Glyph(  # ?
        [
            ([*arc_pts(175, 575, 175, 175, 160, -75), (185, 230)], False),
        ],
        [dot(185, 14, 0)],
    )
    g[0x40] = Glyph(  # @
        [
            ring(230, 310, 100),
            line(330, 430, 330, 220),
            (
                spline_pts([(330, 220), (385, 175), (450, 210), (505, 290), (520, 325)], 10)
                + arc_pts(260, 325, 260, 330, 0, 320)[1:],
                False,
            ),
        ]
    )
    g[0x5B] = Glyph([P((100, 760), (0, 760)), P((0, 760), (0, -120)), P((0, -120), (100, -120))])  # [
    g[0x5D] = mirror_x(g[0x5B])  # ]
    g[0x5C] = mirror_x(g[0x2F])  # \
    g[0x5E] = Glyph([P((0, 470), (140, CAP)), P((140, CAP), (280, 470))])  # ^
    g[0x5F] = Glyph([line(0, -110, 480, -110)])  # _
    g[0x60] = MARKS_DESIGN["grave"].shifted(0, SPACING_REF)  # `
    brace = spline(
        (120, 780), (60, 735), (55, 640), (55, 450), (0, 325), (55, 200),
        (55, 10), (60, -85), (120, -130),
    )
    g[0x7B] = Glyph([brace])  # {
    g[0x7C] = Glyph([line(0, 770, 0, -150)])  # |
    g[0x7D] = mirror_x(g[0x7B])  # }
    wave = [(x, AX + 65 * math.sin(2 * math.pi * x / 360.0)) for x in range(0, 361, 10)]
    g[0x7E] = Glyph([_pc(wave, False)])  # ~

    # Typographic punctuation ------------------------------------------
    g[0x2013] = Glyph([line(0, DASH, 380, DASH)])  # en dash
    g[0x2014] = Glyph([line(0, DASH, 760, DASH)])  # em dash
    rq = comma_shape(0, 709)
    rq.pieces = [line(0, 709, -45, 550)]
    rq.dots = [dot(0, 709)]
    g[0x2019] = rq  # right single quote
    g[0x2018] = rot180(rq, 0, (709 + 550) / 2.0)  # left single quote
    g[0x201A] = comma_shape(0, 14)  # single low-9 quote
    g[0x201A].dots = [dot(0, 14, 0)]
    g[0x201D] = rq.merged(rq, dx=150)  # right double quote
    g[0x201C] = rot180(g[0x201D], 75, (709 + 550) / 2.0)  # left double quote
    low = g[0x201A]
    g[0x201E] = low.merged(low, dx=150)  # double low-9 quote
    g[0x2026] = Glyph(None, [dot(0, 14, 0), dot(200, 14, 0), dot(400, 14, 0)])  # ...
    gl = chevron(0, 260, 125, 120, left=True)
    g[0x2039] = Glyph(gl)  # single guillemot left
    g[0x203A] = Glyph(chevron(120, 260, 125, 120, left=False))
    g[0xAB] = Glyph(gl + chevron(150, 260, 125, 120, left=True))  # «
    g[0xBB] = Glyph(
        chevron(120, 260, 125, 120, left=False) + chevron(270, 260, 125, 120, left=False)
    )  # »

    # Currency, units and operators ------------------------------------
    # euro: two bars at 375 +/- one lattice step; the arc has a dot exactly
    # where each bar crosses it and one dot in between
    eb = math.degrees(math.asin(LATTICE / 375))
    xc = 215 + 210 * math.cos(math.radians(180 - eb))
    g[0x20AC] = Glyph(  # euro
        [
            arc(215, 375, 210, 375, 40, 180 - eb),
            arc(215, 375, 210, 375, 180 - eb, 180 + eb, n=2),
            arc(215, 375, 210, 375, 180 + eb, 320),
            line(xc - LATTICE, 375 + LATTICE, xc + 3 * LATTICE, 375 + LATTICE, n=4),
            line(xc - LATTICE, 375 - LATTICE, xc + 3 * LATTICE, 375 - LATTICE, n=4),
        ],
        mind=45,
    )
    g[0xB0] = Glyph([ring(70, 680, 70)])  # degree
    g[0xD7] = Glyph(  # multiply
        [
            line(0, AX - 120, 120, AX), line(120, AX, 240, AX + 120),
            line(0, AX + 120, 120, AX), line(120, AX, 240, AX - 120),
        ]
    )
    g[0xF7] = Glyph(  # divide
        [line(0, AX, 300, AX)],
        [dot(150, AX + 150, AX + 150), dot(150, AX - 150, AX - 150)],
    )
    g[0xB1] = Glyph(  # plus-minus
        [
            line(0, 420, 130, 420), line(130, 420, 260, 420),
            line(130, 310, 130, 420), line(130, 420, 130, 530),
            line(0, 190, 260, 190),
        ]
    )
    g[0x2212] = Glyph([line(0, AX, 150, AX), line(150, AX, 300, AX)])  # minus
    g[0x2260] = Glyph(  # not equal
        [
            line(0, AX + 85, 300, AX + 85),
            line(0, AX - 85, 300, AX - 85),
            line(240, AX + 170, 60, AX - 170),
        ]
    )
    g[0x2264] = Glyph(  # less-or-equal
        chevron(0, 440, 110, 260, left=True) + [line(0, 190, 260, 190)]
    )
    g[0x2265] = Glyph(  # greater-or-equal
        chevron(260, 440, 110, 260, left=False) + [line(0, 190, 260, 190)]
    )

    # Currency and other symbols ----------------------------------------
    g[0xA2] = Glyph(  # cent
        [arc(215, 345, 200, 300, 40, 320), line(215, 740, 215, 560), line(215, 130, 215, -50)],
        mind=45,
    )
    g[0xA3] = Glyph(  # pound
        [
            _pc(arc_pts(235, 590, 150, 160, 15, 180) + [(85, 0), (390, 0)], False),
            line(0, 330, 260, 330),
        ],
        mind=45,
    )
    g[0xA5] = Glyph(  # yen
        [
            P((0, CAP), (170, 400), (340, CAP)),
            line(170, 400, 170, 0),
            line(10, 260, 330, 260),
            line(10, 150, 330, 150),
        ],
        mind=45,
    )
    s_one = Glyph([s_curve(150, 130, CAP, 300)])
    g[0xA7] = s_one.merged(rot180(s_one, 150, 375))  # section
    g[0xA7].mind = 45
    g[0xB6] = Glyph(  # pilcrow
        [
            arc(210, 565, 160, 185, 90, 270),
            line(210, CAP, 210, 0, n=8),
            line(330, CAP, 330, 0, n=8),
            line(210, CAP, 330, CAP, n=1),
        ],
        mind=45,
    )
    g[0xA9] = Glyph([ring(290, 330, 280), arc(290, 330, 115, 120, 45, 315)], mind=45)  # (c)
    g[0xAE] = Glyph(  # (r)
        [
            ring(290, 330, 280),
            line(250, 215, 250, 445, n=2),
            _pc([(250, 445), (295, 445)] + arc_pts(295, 400, 45, 45, 90, -90) + [(250, 355)], False),
            line(285, 355, 335, 215, n=1),
        ],
        mind=45,
    )
    g[0x2122] = Glyph(  # trade mark
        [
            line(0, CAP, 170, CAP, n=2),
            line(85, CAP, 85, 530, n=2),
            P((235, 530), (235, CAP), (335, 620), (435, CAP), (435, 530)),
        ],
        mind=45,
    )
    g[0xAA] = Glyph(  # feminine ordinal
        [ring(0, 640, 85), line(85, 735, 85, 545, n=2), line(-100, 470, 95, 470, n=2)],
        mind=45,
    )
    g[0xBA] = Glyph([ring(0, 640, 85), line(-100, 470, 95, 470, n=2)], mind=45)  # masculine
    g[0xA1] = rot180(g[0x21], 0, 375)  # inverted exclamation mark
    g[0xBF] = rot180(g[0x3F], 175, 375)  # inverted question mark
    g[0xB7] = Glyph(None, [dot(0, 300, 300)])  # middle dot
    g[0x2022] = Glyph(discs=[(0, 330, 85)])  # bullet
    g[0x25CC] = Glyph(  # dotted circle: base for stand-alone combining marks
        None,
        [
            dot(175 * math.cos(math.radians(30 * k)), 225 + 175 * math.sin(math.radians(30 * k)))
            for k in range(12)
        ],
    )

    # Letters ------------------------------------------------------------
    g[0xC6] = Glyph(  # AE
        [
            line(0, 0, 330, CAP, n=9),
            line(330, 0, 330, CAP, n=8),
            line(330, CAP, 630, CAP, n=3),
            line(330, 0, 630, 0, n=3),
            line(165, 375, 330, 375, n=2),
            line(330, 375, 580, 375, n=3),
        ],
        mind=45,
    )
    g[0x152] = Glyph(  # OE
        [
            arc(240, 375, 240, 375, 90, 270, n=10),
            line(240, CAP, 480, CAP, n=3),
            line(480, CAP, 780, CAP, n=3),
            line(240, 0, 480, 0, n=3),
            line(480, 0, 780, 0, n=3),
            line(480, 0, 480, CAP, n=8),
            line(480, 375, 730, 375, n=3),
        ],
        mind=45,
    )
    g[0xE6] = Glyph(  # ae
        [
            ring(165, 225, 165, 225),
            line(330, 450, 330, 0, n=5),
            _pc(arc_pts(495, 225, 165, 225, 0, 315), False),
            line(330, 225, 660, 225, n=3),
        ],
        mind=45,
    )
    g[0x153] = Glyph(  # oe
        [
            ring(165, 225, 165, 225),
            _pc(arc_pts(470, 225, 165, 225, 0, 315), False),
            line(305, 225, 635, 225, n=3),
        ],
        mind=45,
    )
    thorn_bowl = [(0, 562.5)] + arc_pts(150, 375, 195, 187.5, 90, -90) + [(0, 187.5)]
    g[0xDE] = Glyph([line(0, CAP, 0, 0, n=8), _pc(thorn_bowl, False)], mind=45)  # Thorn
    g[0xFE] = Glyph([line(0, CAP, 0, -225, n=10), ring(165, 225, 165, 225)], mind=45)  # thorn
    g[0xF0] = Glyph(  # eth
        [
            ring(165, 225, 165, 225),
            line(330, 0, 330, 560, n=6),
            spline((330, 560), (310, 650), (240, 715), (150, 745), n=3),
            line(236, 562.5, 424, 562.5, n=2),
        ],
        mind=45,
    )
    for cp, name in SPACING.items():  # spacing versions of the accents
        ref = SPACING_REF if MARK_KIND[name] == "top" else 0
        g[cp] = MARKS_DESIGN[name].shifted(0, ref)
    return g


# ---------------------------------------------------------- accent marks
# Mark shapes are drawn around x = 0.  Top marks have their lowest centre-line
# point at y = 0, bottom marks their highest point at y = 0 (dots: the dot
# sits 20 units above / on that line).  A mark is placed so that this line is
# 100 units above the top (or below the bottom) of the base glyph's centre-line.
SPACING_REF = 600   # height of the spacing accents (U+00A8, U+00B4 ...)
TOP_REF = 550       # default height of the combining marks (over x-height)
TOP_OFFSET = 100    # mark reference line above the base glyph's centre-line top
BOTTOM_OFFSET = {"Regular": 45, "Tracing": 94}  # cedilla and ogonek: attached
COMMA_OFFSET = 100


def _marks():
    wave = [
        (x, 28 + 28 * math.sin(2 * math.pi * (x + 90) / 180.0)) for x in range(-90, 91, 6)
    ]
    m = {
        "grave": Glyph([line(-35, 70, 35, 0, n=1)]),
        "acute": Glyph([line(-35, 0, 35, 70, n=1)]),
        "circumflex": Glyph([P((-60, 0), (0, 64), (60, 0), n=2)]),
        "caron": Glyph([P((-60, 64), (0, 0), (60, 64), n=2)]),
        "breve": Glyph([arc(0, 64, 60, 64, 180, 360, n=2)]),
        "macron": Glyph([line(-65, 0, 65, 0, n=1)]),
        "tilde": Glyph([_pc(wave, False, 4)]),
        "ring": Glyph([ring(0, 48, 48, 48, n=4)]),
        "hungarumlaut": Glyph([line(-100, 0, -30, 70, n=1), line(30, 0, 100, 70, n=1)]),
        "dotaccent": Glyph(None, [dot(0, 20)]),
        "dieresis": Glyph(None, [dot(-90, 20), dot(90, 20)]),
        "dieresis.narrow": Glyph(None, [dot(-50, 20), dot(50, 20)]),
        "turnedcomma": Glyph([line(0, 20, 40, 130, n=1)], [dot(0, 20)]),
        "cedilla": Glyph(
            [spline((0, 0), (-5, -50), (35, -95), (55, -140), (30, -175), (-20, -170), n=3)]
        ),
        "ogonek": Glyph([spline((0, 0), (0, -55), (25, -100), (70, -118), (105, -95), n=2)]),
        "commaaccent": Glyph([line(0, 0, -40, -110, n=1)], [dot(0, 0)]),
        # apostrophe-like caron used on l, d, t, L (not attached by anchors)
        "caron.alt": Glyph([line(0, 0, 0, 95, n=1)]),
    }
    for gl in m.values():
        gl.mind = 30
    return m


MARKS_DESIGN = _marks()

MARK_KIND = {  # where a mark attaches: base anchor name
    "grave": "top", "acute": "top", "circumflex": "top", "caron": "top",
    "breve": "top", "macron": "top", "tilde": "top", "ring": "top",
    "hungarumlaut": "top", "dotaccent": "top", "dieresis": "top",
    "dieresis.narrow": "top", "turnedcomma": "top",
    "cedilla": "bottom", "commaaccent": "bottom", "ogonek": "ogonek",
}

COMBINING = {
    0x0300: "grave", 0x0301: "acute", 0x0302: "circumflex", 0x0303: "tilde",
    0x0304: "macron", 0x0306: "breve", 0x0307: "dotaccent", 0x0308: "dieresis",
    0x030A: "ring", 0x030B: "hungarumlaut", 0x030C: "caron",
    0x0326: "commaaccent", 0x0327: "cedilla", 0x0328: "ogonek",
}

SPACING = {
    0xA8: "dieresis", 0xAF: "macron", 0xB4: "acute", 0xB8: "cedilla",
    0x2C6: "circumflex", 0x2C7: "caron", 0x2D8: "breve", 0x2D9: "dotaccent",
    0x2DA: "ring", 0x2DB: "ogonek", 0x2DC: "tilde", 0x2DD: "hungarumlaut",
}

# Glyphs that are the supplied letter plus extra strokes (coordinates are in
# the frame of the supplied glyph; its left stem is at x = 97).
_bar_d = Glyph([line(3.25, 375, 284.5, 375, n=3)], mind=45)
_slash_l = Glyph([line(15, 330, 179, 420, n=2)], mind=45)
EXTRAS = {
    0x110: ("D", _bar_d),
    0xD0: ("D", _bar_d),
    0x111: ("d", Glyph([line(333.25, 562.5, 520.75, 562.5, n=2)], mind=45)),
    0x126: ("H", Glyph([line(3.25, 562.5, 595.75, 562.5, n=6)], mind=45)),
    0x127: ("h", Glyph([line(3.25, 562.5, 190.75, 562.5, n=2)], mind=45)),
    0x141: ("L", _slash_l),
    0x142: ("l", _slash_l),
    0xD8: ("O", Glyph([line(147, 60, 647, 690, n=9)], mind=45)),
    0xF8: ("o", Glyph([line(137, 50, 387, 400, n=5)], mind=45)),
}


NAMES = {
    0x20: "space", 0xA0: "uni00A0",
    0x2018: "quoteleft", 0x2019: "quoteright", 0x201A: "quotesinglbase",
    0x201C: "quotedblleft", 0x201D: "quotedblright", 0x201E: "quotedblbase",
    0x2039: "guilsinglleft", 0x203A: "guilsinglright",
    0x2212: "minus", 0x2260: "notequal", 0x2264: "lessequal", 0x2265: "greaterequal",
}
