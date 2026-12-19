# sources/

Editable sources and build tooling.

| Path | Purpose |
|---|---|
| `InRainbowKids-Regular.ufo` | Source of the "In Rainbow Kids" family (UFO3; open in RoboFont, Glyphs, FontForge, etc.) |
| `InRainbowKidsTracing-Regular.ufo` | Source of the "In Rainbow Kids Tracing" family |
| `scripts/build.py` | Compiles the UFOs to `fonts/ttf/` and `fonts/webfonts/` (fontmake plus small post-processing: `prep`, `meta`, WOFF2) |
| `build.sh` | One-command wrapper around `scripts/build.py` |
| `scripts/make_sources.py` | Generator that creates both UFOs from `legacy/` and the centre-line designs |
| `scripts/glyph_designs.py` | Centre-line designs of the generated glyphs (punctuation, symbols, operators, accents) |
| `scripts/make_readme_image.py` | Renders `documentation/in-rainbow-kids.png` from the built fonts |
| `legacy/` | The original TTFs the first UFOs were imported from |
| `config.yaml` | gftools-builder configuration (tested: `gftools builder sources/config.yaml` builds both fonts and they pass Font Bakery) |

The Python dependencies are in [`../requirements.txt`](../requirements.txt).

## Build

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python sources/scripts/build.py   # or ./sources/build.sh
```

`gftools builder sources/config.yaml` also works; it additionally autohints the fonts but does not write the `meta` table, so `scripts/build.py` is the build used for the files in `fonts/`.

## Glyph construction

Letters are monoline: the Regular style is a 54 unit round pen on a centre-line; the Tracing style is a row of 36 unit dots on the same centre-line, spaced about 94 units apart.
Vertical centre-line positions: baseline 0, x-height 450, cap height 750.
The generated punctuation follows the same construction.

## Editing

The UFOs are the source of truth for the font files. Glyphs can be edited in two ways:

- **In a font editor** (RoboFont, Glyphs, FontForge ...): edit the UFOs directly and do **not** run `scripts/make_sources.py` again, because it regenerates both UFOs from scratch and would overwrite your edits.
- **By script**: edit the centre-line designs in `scripts/glyph_designs.py` (or the construction code in `scripts/make_sources.py`), run `scripts/make_sources.py` to regenerate the UFOs, then `scripts/build.py`.
