# source/

Editable sources and build tooling.

| Path | Purpose |
|---|---|
| `InRainbowKids-Regular.ufo` | Source of the "In Rainbow Kids" family (UFO3; open in RoboFont, Glyphs, FontForge, etc.) |
| `InRainbowKidsTracing-Regular.ufo` | Source of the "In Rainbow Kids Tracing" family |
| `scripts/build.py` | Compiles the UFOs to `fonts/ttf/` and `fonts/webfonts/` (fontmake plus small post-processing) |
| `scripts/make_sources.py` | One-off generator that created the UFOs from `legacy/` and added the punctuation and operators |
| `scripts/glyph_designs.py` | Centre-line designs of the generated glyphs (punctuation, symbols, operators) |
| `legacy/` | The original TTFs the first UFOs were imported from |
| `config.yaml` | gftools-builder configuration (not yet tested with gftools-builder) |
| `requirements.txt` | Python dependencies for the scripts |

## Build

```sh
python3 -m venv .venv
.venv/bin/pip install -r source/requirements.txt
.venv/bin/python source/scripts/build.py
```

## Glyph construction

Letters are monoline: the Regular style is a 54 unit round pen on a centre-line; the Tracing style is a row of 36 unit dots on the same centre-line, spaced about 94 units apart.
Vertical centre-line positions: baseline 0, x-height 450, cap height 750.
The generated punctuation follows the same construction.

## Editing

The UFOs are the source of truth. If you edit glyphs in a font editor, do **not** run `scripts/make_sources.py` again: it regenerates both UFOs from scratch and would overwrite your edits. To change a generated glyph by script instead, edit `scripts/glyph_designs.py` and run both scripts.
