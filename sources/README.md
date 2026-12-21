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
| `scripts/overshoot.py` | Which curves and apexes overshoot, and by how much |
| `scripts/make_overshoot_image.py` | Renders `documentation/test-overshoot.png` (seven coloured lines, without / with overshoot) |
| `scripts/make_readme_image.py` | Renders `documentation/in-rainbow-kids.png` from the built fonts |
| `scripts/make_test_image.py` | Renders the spacing test sheet `documentation/test-frohe-weihnachten.png` |
| `scripts/make_kerning_image.py` | Renders `documentation/test-kerning.png` (seven coloured lines, without / with kerning) |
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
Round and pointed forms overshoot these by 10 units (`scripts/overshoot.py`).
The generated punctuation follows the same construction.

## Editing

This project is developed **by script**. The design sources are the centre-line
definitions in `scripts/glyph_designs.py` and the construction code in
`scripts/make_sources.py` (together with the original outlines in `legacy/`).
The two UFOs are generated from them, are committed so that any UFO-capable
tool and the Google Fonts builder can use them, and are what gets compiled.

To change a glyph:

1. Edit `scripts/glyph_designs.py` (or `scripts/make_sources.py`).
2. Run `scripts/make_sources.py` to regenerate both UFOs.
3. Run `scripts/build.py` to compile the fonts.

Do not hand-edit the UFOs: the next run of `scripts/make_sources.py` would
overwrite the edits. If you prefer a font editor, open the UFOs, then copy the
result back into the scripts or discuss switching the project to UFO-first
development in an issue.
