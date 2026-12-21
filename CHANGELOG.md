# Changelog

## 1.0.2 — 2026-12-22

- Added overshoot: round and pointed forms now reach 10 units past the flat
  letters at the baseline, x-height, cap height and descender (`O C G S o c e s`,
  bowls, shoulders, `A V W v w`, round figures and symbols, and the letters
  derived from them), so they no longer look smaller. Flat edges, stems, stroke
  ends and advance widths are unchanged, and Regular and Tracing move together.
  Settings are in `sources/scripts/overshoot.py`.
- Added `sources/scripts/make_overshoot_image.py` and
  `documentation/test-overshoot.png` (seven coloured lines, without / with
  overshoot).
- Added pair kerning (`kern` feature) for letters whose bar, arms or diagonals
  overhang the letter that follows: `T Y V W F P` before lowercase letters (`Ta
  Ye Vo Wa Fe Po …`) and `f r v w y` before lowercase letters (`fa re ya …`),
  including accented forms. The uniform 70 unit side bearings looked too loose
  there. Kern values are set in `KERN` in `sources/scripts/make_sources.py` and
  were checked so that no kerned pair comes closer than the normal letter gap.
- Added `sources/scripts/make_kerning_image.py` and
  `documentation/test-kerning.png` (seven coloured lines, without / with kerning).
- Regenerated the README image.


## 1.0.1 — 2026-12-20

- Fixed spacing of `A`, `4` and `7` (and all `A` variants: `Ä À Á Â Ã Å Ā Ą`): the
  outlines sat 70–79 units too far left in their advance, leaving a gap after the
  letter (e.g. "WEIHNA CHTEN"). Side bearings now match the other capitals.
- Tracing `X` redrawn: both diagonals have 8 equal steps and meet in a single
  shared dot exactly in the middle (like the lowercase `x`).
- Added `sources/scripts/make_test_image.py` (visual test sheet).

## 1.0.0 — 2026-12-19

- First release.
- Two families: In Rainbow Kids (Regular) and In Rainbow Kids Tracing (dotted).
- Added punctuation, typographic quotation marks and dashes, ellipsis, guillemets,
  `€`, `°` and mathematical operators `+ − = < > ± × ÷ ≠ ≤ ≥` (plus no-break space).
- Operators share one advance width.
- Fixed glyph metrics: side bearings now match the outlines, near-vertical and
  near-horizontal stems are exactly straight.
- Tracing style is now its own family (name ID 1 "In Rainbow Kids Tracing",
  style "Regular") so that it can be installed and published independently.
- Vertical metrics: hhea = typo = win ascent 1000 / descent −350, USE_TYPO_METRICS set (room for accents on capitals).
- Complete GF Latin Core coverage (324 characters): 139 accented letters, Æ Œ Ð Þ Ø Ł Đ Ħ ı ȷ ẞ æ œ ð þ ø ł đ ħ, symbols ¢ £ ¥ § ¶ © ® ™ ª º ¡ ¿ · •, spacing and combining accents, dotted circle.
- Added `mark` GPOS positioning, GDEF classes and a `ccmp` rule for dotless i / j under accents.
- Redesigned `g` (straight stem, hook tail) and `k` (vertical stem, both arms from the stem).
- Redrawn on one regular dot lattice (crossings are shared dots, no crowded
  neighbours): `A`, `4`, `7`, `#`, `&` and `€`.
- Added `gasp`, `prep` and `meta` tables; embedding is unrestricted (fsType 0).
- Editable UFO sources and build scripts added; WOFF2 files provided.

