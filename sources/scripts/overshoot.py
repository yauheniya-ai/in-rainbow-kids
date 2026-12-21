"""Overshoot: round and pointed forms reach slightly past flat ones.

At the same height, curves and apexes look shorter than flat strokes.  For each
glyph listed here, the curve (or apex) that touches the baseline, x-height, cap
height or descender is pushed ``OVERSHOOT`` units further out.  The shift fades
out smoothly towards the rest of the glyph; flat edges, stems and stroke ends
on those lines stay where they are.

All positions are centre-line coordinates, so the Regular outline and the
Tracing dots move by the same amount.
"""

OVERSHOOT = 10
REACH = 40  # ink further than this beyond the line is not part of the curve


def _top(start, line, apex=None, left=None, right=None):
    """Push up what is near ``line``; the shift grows from 0 at y = ``start``.
    ``left`` / ``right`` are x positions where it has faded out completely
    (used to leave stems alone); ``apex`` is where it has its full size."""
    return (1, start, line, apex, left, right)


def _bottom(start, line=0, apex=None, left=None, right=None):
    return (-1, start, line, apex, left, right)


def _round_cap(**x):
    return [_top(375, 750, **x), _bottom(375, **x)]


def _round_lower(**x):
    return [_top(270, 450, **x), _bottom(180, **x)]


# x-positions: inner edge of the left (124) / right (400) stem of a bowl
_BOWL_RIGHT_OF_STEM = dict(apex=262, left=124)
_BOWL_LEFT_OF_STEM = dict(apex=262, right=400)
_SHOULDER = _top(300, 450, apex=236, left=124)

# Letters and figures (final glyph coordinates of the supplied letters)
LETTERS = {
    **{c: _round_cap() for c in "CGO0"},
    "Q": [_top(375, 750), _bottom(375, apex=394, right=600)],  # not the tail
    "S": [_top(500, 750), _bottom(250)],
    "J": [_bottom(250)],
    "U": [_bottom(250)],
    "A": [_top(310, 750)],  # apex; the cross bar stays
    "V": [_bottom(750)],
    "W": [_bottom(750), _top(300, 750, apex=427, left=262, right=592)],
    **{c: _round_lower() for c in "cos"},
    "e": _round_lower(),
    "a": _round_lower(**_BOWL_LEFT_OF_STEM),
    "b": _round_lower(**_BOWL_RIGHT_OF_STEM),
    "d": _round_lower(**_BOWL_LEFT_OF_STEM),
    "p": _round_lower(**_BOWL_RIGHT_OF_STEM),
    "q": _round_lower(**_BOWL_LEFT_OF_STEM),
    "g": _round_lower(**_BOWL_LEFT_OF_STEM) + [_bottom(-150, -225)],
    "j": [_bottom(-150, -225)],
    "f": [_top(600, 750)],
    "t": [_bottom(100)],
    "h": [_SHOULDER],
    "n": [_SHOULDER],
    "m": [_top(300, 450, apex=210, left=124)],
    "r": [_top(300, 450, apex=277, left=124)],
    "u": [_bottom(150, apex=235, right=356)],
    "v": [_bottom(450)],
    "w": [_bottom(450), _top(180, 450, apex=337, left=216, right=458)],
    "ß": [_top(560, 750)],
    "2": [_top(560, 750)],
    "3": [_top(560, 750), _bottom(190)],
    "5": [_bottom(200)],
    "6": [_bottom(200)],
    "8": [_top(560, 750), _bottom(190)],
    "9": [_top(560, 750)],
}

# Glyphs of glyph_designs.py (coordinates as written there)
DESIGNS = {
    "?": [_top(575, 750)],
    "¿": [_bottom(175)],
    "%": [_top(675, 750, apex=75, right=200), _bottom(75, apex=425, left=300)],
    "&": [_top(600, 750), _bottom(150, apex=180, right=400)],
    "€": [_top(560, 750), _bottom(190)],
    "£": [_top(590, 750)],
    "§": [_top(600, 750), _bottom(150)],
    "æ": _round_lower(apex=165, right=303) + _round_lower(apex=495, left=357),
    "œ": _round_lower(),
    "þ": _round_lower(apex=165, left=27),
    "ð": _round_lower(apex=165, right=303),
}


def _fade(x, apex, zero):
    t = min(1.0, max(0.0, (x - zero) / (apex - zero)))
    return t * t * (3 - 2 * t)


def shift_y(bumps, x, y):
    """Vertical displacement of the point (x, y)."""
    total = 0.0
    for sign, start, line, apex, left, right in bumps:
        if sign * (y - line) > REACH:
            continue
        weight = min(1.0, max(0.0, (y - start) / (line - start)))
        if left is not None and x < apex:
            weight *= _fade(x, apex, left)
        if right is not None and x > apex:
            weight *= _fade(x, apex, right)
        total += sign * OVERSHOOT * weight
    return total


def apply(style, glyph, bumps, dx=0):
    """Add overshoot to a UFO glyph whose design x is shifted by ``dx``."""
    for contour in glyph.contours:
        if style == "Regular":
            for p in contour.points:
                p.y = int(round(p.y + shift_y(bumps, p.x - dx, p.y)))
        else:  # every contour is one dot: move it as a whole, keep it round
            xs = [p.x for p in contour.points]
            ys = [p.y for p in contour.points]
            d = int(round(shift_y(bumps, (min(xs) + max(xs)) / 2 - dx,
                                  (min(ys) + max(ys)) / 2)))
            for p in contour.points:
                p.y += d
