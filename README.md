# In Rainbow Kids

![In Rainbow Kids and In Rainbow Kids Tracing](documentation/in-rainbow-kids.png)

**An open-source educational typeface family for learning, reading and handwriting practice.**

In Rainbow Kids is a friendly educational font family intended for children, educators, parents, publishers and educational software. It brings together a regular reading style and a dotted tracing style for handwriting activities.

## Families

The two styles are separate font families, so each can be installed, used and published on its own (this is also how Google Fonts handles them).

| Family name | File | Intended use |
|---|---|---|
| In Rainbow Kids | `InRainbowKids-Regular.ttf` | Reading, worksheets, learning materials and children's content |
| In Rainbow Kids Tracing | `InRainbowKidsTracing-Regular.ttf` | Letter tracing and handwriting practice |

Both styles have identical metrics and character sets, so text set in Regular can be switched to Tracing without reflowing.

## Download and install

- [`fonts/ttf/`](fonts/ttf/) – TrueType fonts for desktop and app use. **These are the files to install.**
- [`fonts/webfonts/`](fonts/webfonts/) – WOFF2 versions of the same fonts for self-hosted websites.

OpenType/CFF (`.otf`) files are not provided; the TrueType files work in all current operating systems, office and design applications.

## Web usage

```css
@font-face {
  font-family: "In Rainbow Kids";
  src: url("fonts/webfonts/InRainbowKids-Regular.woff2") format("woff2"),
       url("fonts/ttf/InRainbowKids-Regular.ttf") format("truetype");
  font-style: normal;
  font-weight: 400;
  font-display: swap;
}

@font-face {
  font-family: "In Rainbow Kids Tracing";
  src: url("fonts/webfonts/InRainbowKidsTracing-Regular.woff2") format("woff2"),
       url("fonts/ttf/InRainbowKidsTracing-Regular.ttf") format("truetype");
  font-style: normal;
  font-weight: 400;
  font-display: swap;
}
```

## Specimen

Open [`specimen/index.html`](specimen/index.html) in a browser. It previews both families using the files in `fonts/`.

## Character coverage

Each font contains 324 encoded characters and covers the Google Fonts **GF Latin Core** glyph set:

- Letters: A–Z, a–z, 139 precomposed accented letters (Á À Â Ã Å Ä Ç Č Ğ Ł Ń Ő Š Ž ...) and the special letters Æ æ Œ œ Ð ð Đ đ Ħ ħ Ł ł Ø ø Þ þ ı ȷ ẞ ß
- Digits: 0–9
- ASCII punctuation and symbols: `! " # $ % & ' ( ) * + , - . / : ; < = > ? @ [ \ ] ^ _ ` { | } ~`
- Typographic punctuation: – — ‘ ’ ‚ “ ” „ … « » ‹ › ¡ ¿ · •
- Mathematical operators and symbols: `+ − = < > ± × ÷ ≠ ≤ ≥`, `° ¢ £ ¥ € § ¶ © ® ™ ª º`
- Spacing accents (` ´ ˆ ˇ ˘ ¯ ˜ ˚ ˝ ˙ ¨ ¸ ˛) and combining marks (U+0300 range), positioned with GPOS `mark` anchors; a `ccmp` rule swaps i / j for the dotless forms under accents
- Dotted circle (U+25CC), space and no-break space

This covers English, German and most Latin-script European languages.

## Building from source

The editable sources are the two UFO font sources in [`sources/`](sources/). To rebuild the fonts (TTF and WOFF2) with one command:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python sources/scripts/build.py   # or: ./sources/build.sh
```

The UFOs can also be built with the standard Google Fonts builder: `gftools builder sources/config.yaml`.

To check the fonts against the Google Fonts profile:

```sh
.venv/bin/fontbakery check-googlefonts fonts/ttf/*.ttf
```

See [`sources/README.md`](sources/README.md) for details.

## License

In Rainbow Kids is released under the **SIL Open Font License, Version 1.1**. See [`OFL.txt`](OFL.txt). No Reserved Font Name is declared.

This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is in this repo as [`OFL.txt`](OFL.txt) and is also available with a FAQ at <https://openfontlicense.org>.

## Contributing

Contributions such as bug reports, glyph improvements, additional language coverage and documentation fixes are welcome.

Before submitting a font change, please:
- Explain the change and the glyphs/styles affected.
- Include source-file changes (UFO) where possible.
- Test the generated font in common applications.
- Ensure that contributions can be distributed under OFL 1.1.

## Credits

Created and designed by **Yauheniya Varabyova** (type design, font engineering and project maintenance). See [`AUTHORS.txt`](AUTHORS.txt) for the copyright holders and [`CONTRIBUTORS.txt`](CONTRIBUTORS.txt) for everyone who contributed.

## Project status

Version 1.0.0. See [`CHANGELOG.md`](CHANGELOG.md).
