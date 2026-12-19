# Changelog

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
- Vertical metrics: hhea = typo (950 / −350), win 950 / 350, USE_TYPO_METRICS set.
- Added `gasp`, `prep` and `meta` tables; embedding is unrestricted (fsType 0).
- Editable UFO sources and build scripts added; WOFF2 files provided.

