# InRainbowKids

**An open-source educational typeface family for learning, reading and handwriting practice.**

InRainbowKids is a friendly educational font family intended for children, educators, parents, publishers and educational software. It brings together a regular reading style and a dotted tracing style for handwriting activities.

## Styles

| Family style | File | Intended use |
|---|---|---|
| Regular | `InRainbowKids-Regular.ttf` | Reading, worksheets, learning materials and children's content |
| Tracing | `InRainbowKids-Tracing.ttf` | Letter tracing and handwriting practice |

The supplied TTF files are included in `fonts/`. Their internal family name, style names, copyright and license metadata have been aligned with this project.

## Quick start

1. Download the TTF files from the [`fonts/`](fonts/) directory.
2. Install them on your computer, or use them in an application that supports custom fonts.
3. For web projects, generate WOFF2 webfont files from the TTFs and serve them in accordance with the OFL.

Example CSS (after adding WOFF2 files):

```css
@font-face {
  font-family: "InRainbowKids";
  src: url("./InRainbowKids-Regular.woff2") format("woff2");
  font-style: normal;
  font-weight: 400;
  font-display: swap;
}

@font-face {
  font-family: "InRainbowKids Tracing";
  src: url("./InRainbowKids-Tracing.woff2") format("woff2");
  font-style: normal;
  font-weight: 400;
  font-display: swap;
}
```

## Specimen

Open [`specimen/index.html`](specimen/index.html) in a browser after adding the font files. It previews both styles using the local TTF files.

## Source files

Place the editable project files and any build scripts in [`source/`](source/). Keep the source files needed to maintain and improve the typeface. Do not include third-party material unless its license permits inclusion.

## Character coverage

Complete this section after checking the actual fonts:

- Included characters: A–Z, a–z, digits 0–9, space, and Ä Ö Ü ä ö ü ß.
- This is a limited Latin character set, suitable for basic English and German words using the included characters.
- Most punctuation and symbols are not currently included (including common marks such as comma, period, question mark and exclamation mark).
- Additional languages and characters require further glyph development.

Do not claim language or character support until it has been checked against the actual font files.

## License

InRainbowKids is intended to be released under the **SIL Open Font License, Version 1.1**. See [`OFL.txt`](OFL.txt).

This package uses no Reserved Font Name declaration. Modified versions may retain the InRainbowKids name, subject to the OFL's other conditions. The copyright attribution is set to Yauheniya Varabyova; confirm that this accurately reflects ownership before publishing.

## Contributing

Contributions such as bug reports, glyph improvements, additional language coverage and documentation fixes are welcome.

Before submitting a font change, please:
- Explain the change and the glyphs/styles affected.
- Include source-file changes where possible.
- Test the generated font in common applications.
- Ensure that contributions can be distributed under OFL 1.1.

## Credits

Created and designed by **Yauheniya Varabyova**. See [`AUTHORS.txt`](AUTHORS.txt) for authorship and copyright information.

## Project status

**Pre-release packaging template.** Replace all bracketed placeholders, add the actual font binaries and editable source files, verify metadata and character coverage, and test the fonts before making a public release.
