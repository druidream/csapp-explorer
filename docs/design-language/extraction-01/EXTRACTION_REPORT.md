# CSAPP Design Language Extraction 01

Extraction report for one lecture deck. This is a research record, not a
redesign. Declared rules, observed usage, and researcher labels are kept
separate.

## Scope and sources

| Item | Value |
| --- | --- |
| Task | Color and typography extraction |
| PPTX | `02-bits-bytes-ints.pptx` |
| PPTX SHA-256 | `5993f8be42a38fc9db407d191802b88cde8ee32e6207838fc2ccebf843f32dcc` |
| PDF | `02-bits-bytes-ints.pdf` |
| PDF SHA-256 | `d6f5445730020fe6e6d02e9d52179bd91687a456b76be325e35f78160b5f5ba3` |
| Slide / page count | 65 / 65 |
| Canvas | 4:3, 9144000 × 6858000 EMU; PDF 720 × 540 pt |

The PPTX core metadata still carries an older title string
(`Introduction to Computer Systems 15-213/18-243, spring 2009 1st Lecture`).
The visible title slide identifies a later 15-213/14-513/15-513 lecture on
Bits, Bytes, and Integers. Metadata is recorded as file evidence, not as a
reliable edition label.

The source PPTX and PDF are **not** stored in this repository. Re-run the
scripts against the original files.

Existing CSAPP Explorer site styles were not used as research input.

## Method

1. Parse the PPTX as OOXML: themes, slide masters, layouts, slides, tables,
   pictures, and OLE embeddings.
2. Resolve style inheritance: theme → master `txStyles` / placeholders →
   layout placeholders → slide shape / paragraph / run overrides.
3. Resolve `schemeClr` through each master's color map. Apply common
   transforms (`tint`, `shade`, `lumMod`, `lumOff`, `satMod`, `alpha`).
4. Count observed text by characters and runs; count shape fills by count
   and area; keep slide numbers on every record.
5. Parse the PDF with `pypdf` and `pdfplumber` for embedded font names,
   sizes, text colors, and vector fills/strokes.
6. Rasterize selected PDF pages on macOS for visual cross-check. Those
   rasters are not committed.

Reproduce:

```sh
python3 docs/design-language/extraction-01/scripts/run_extraction.py \
  --pptx /path/to/02-bits-bytes-ints.pptx \
  --pdf /path/to/02-bits-bytes-ints.pdf
```

Optional page rasters:

```sh
python3 docs/design-language/extraction-01/scripts/render_pdf_pages.py \
  --pdf /path/to/02-bits-bytes-ints.pdf \
  --out /tmp/csapp-dle-01 \
  --pages 1,2,3,9,14,37,50,63
```

Structured output lives in `data/`. Run records omit lecture prose and keep
length, fingerprint, and a coarse text class.

## Evidence classes

- **Declared:** values written in theme, master, layout, or run XML.
- **Observed:** frequencies and combinations measured on resolved PPTX
  styles and/or PDF painting.
- **Inferred:** researcher labels such as “data navy” or “warning banner”.
  These are reuse aids, not claims about author intent.

## Declared structure

### Masters, layouts, themes

| Master | Theme | Used by slides | Role in this deck |
| --- | --- | --- | --- |
| `slideMaster1.xml` | `theme1.xml` Title Slide | 1–2 | Cover photo and title slide |
| `slideMaster2.xml` | `theme2.xml` Title and Content | 3–65 | Almost all teaching slides |

`theme3.xml` belongs to the notes master. `theme4.xml` belongs to the
handout master and is the generic Office palette. Neither is the on-slide
teaching theme.

Layout usage:

| Layout | Count |
| --- | --- |
| Title and Content (`slideLayout13.xml`) | 57 |
| Title Only (`slideLayout17.xml`) | 4 |
| Title and Content on master 1 (`slideLayout2.xml`) | 2 |
| Two Content (`slideLayout15.xml`) | 1 |
| Title Slide on master 2 (`slideLayout12.xml`) | 1 |

### Declared content-theme palette (`theme2.xml`)

| Token | Hex |
| --- | --- |
| dk1 / tx1 | `#000000` |
| lt1 / bg1 | `#FFFFFF` |
| dk2 | `#000000` |
| lt2 / bg2 | `#C0C0C0` |
| accent1 | `#990000` |
| accent2 | `#333399` |
| accent3 | `#FFFFFF` |
| accent4 | `#000000` |
| accent5 | `#CAAAAA` |
| accent6 | `#2D2D8A` |
| hlink | `#009999` |
| folHlink | `#99CC00` |

Both teaching masters map `bg1→lt1`, `tx1→dk1`, `bg2→lt2`, `tx2→dk2`.
Master background is `bg1` (white). A full-width header rectangle uses
`accent1`.

### Declared content-theme fonts (`theme2.xml`)

- Major latin: `Calibri Bold`
- Minor latin: `Calibri Bold`
- East Asian major/minor: Hiragino Sans faces

Master 2 text styles:

| Style | Level | Size | Latin | Bullet |
| --- | --- | --- | --- | --- |
| title | 1 | 36 pt | `+mj-lt` → Calibri Bold | none |
| body | 1 | 24 pt | `+mn-lt` → Calibri Bold | Wingdings 2 `¢`, `#990000` |
| body | 2 | 20 pt | Calibri | Wingdings `§`, `#990000` |
| body | 3 | 20 pt | Calibri | Wingdings `§`, `#000000` |
| other | 1 | 18 pt | `+mn-lt` → Calibri Bold | none |

Master 1 body is 20 pt Calibri at every level, with no declared bullets.

## Observed color

### Stable canvas and chrome

Observed on every slide, including the cover:

- Background `#FFFFFF`
- Header bar `#990000` (declared `accent1`; PDF fill RGB 0.6, 0, 0)
- Wordmark “Carnegie Mellon”: PPTX Times New Roman 12 pt bold `#FFFFFF`;
  PDF `TimesNewRomanPS-BoldMT` 12 pt white
- Footer citation: Calibri ~10 pt `#000000`
- Page number: Calibri Bold ~10 pt `#000000`

Header bar fill count in PPTX shapes: 65, one per slide after master
inheritance.

### Slide text colors (PPTX resolved runs, 21,799 characters)

| Hex | Characters | Slides | Notes |
| --- | --- | --- | --- |
| `#000000` | 18,211 | 1–65 | Default text |
| `#000066` | 1,152 | 5, 9, 12, 14–16, 18, 50, 51, 63, 64 | Data / table / listing text |
| `#A6A6A6` | 715 | 10, 19, 36, 43, 49, 61 | Dimmed agenda items |
| `#FFFFFF` | 568 | several | Inverse text, including some mono runs |
| `#C0C0C0` | 255 | 10, 19, 36, 43, 49 | Secondary dimmed agenda items |
| `#009999` | 254 | 4, 35 | Hyperlinks after theme `hlink` resolution |
| `#C00000` | 187 | 17, 18, 26, 32, 41, 62, 65 | Emphasis / callout-related text |
| `#909090` | 165 | 45, 47 | Gray example labels |
| `#CC0000` | 118 | 12, 50, 51 | Annotation / result highlighting |
| `#7F7F7F` | 76 | 3, 65 | Local gray labels |
| `#800000` | 43 | 64 | Local dark red |
| `#980002` | 23 | 63 | Near-accent red |
| `#FF0000` | 20 | 13, 31 | Local bright red text |
| `#BFBFBF` | 12 | 1 | Residual gray |

PDF text colors agree on the same set, and add `#990000` for painted
bullet glyphs (356 characters). PPTX stores bullets as paragraph
properties, not as text runs.

### Shape fills (PPTX, including inherited header)

| Hex | Shape count | Area rank | Observed use |
| --- | --- | --- | --- |
| `#FFFFFF` | 448 | high | Default boxes, inverse cells |
| `#FF0000` | 78 | medium | Number-line dots, slides 20–22, 25, 31 |
| `#990000` | 65 | highest | Header bar |
| `#D1D1F0` | 51 | medium | Lavender diagram cells, slides 38, 56–60 |
| `#FFFF99` | 47 | medium | Yellow memory / table cells |
| `#EFBFBF` | 27 | medium | Pink sign/carry cells |
| `#A8E799` | 9 | low | Green highlight cells |
| `#A2A2E1` | 9 | tiny | Local periwinkle |
| `#F2F2F2` | 7 | high area | Code / listing panels |
| `#F1C7C7` | 3 | low | Pink mapping cells |
| `#CDF1C5` | 3 | medium area | Green mapping cells |
| `#00FF99` | 2 | tiny declared area; visually large bands | Slide 5 signal diagram |
| `#FF9999` | 2 | tiny | Carry-bit highlight, slides 50–51 |
| `#00CCFF` | 2 | low | Local cyan, slides 57–58 |
| `#C00000` | 1 | large | Slide 17 callout fill |
| `#FFC000` | 1 | large | Slide 42 warning banner |

Table cell fills: `#F2F2F2` 104, `#CDF1C5` 24, `#F1C7C7` 20, `#FFFFFF` 8,
`#FFFF99` 3.

Line colors: `#000000` 384, `#000066` 312, `#CC0000` 99, plus small counts
of `#003300`, `#FF5050`, `#F1C7C7`, `#A8E799`, `#909090`.

### Declared versus observed palette

- `#990000` is both declared (`accent1`) and globally used.
- `#009999` is declared (`hlink`) and observed on the two link slides.
  PPTX runs do not store the hex; PowerPoint applies the theme link color.
- `#333399` is declared (`accent2`) but was **not** the navy measured on
  hex tables, listings, or diagram strokes. Observed navy is `#000066`.
- `#CAAAAA`, `#2D2D8A`, and `#99CC00` are declared and were not observed
  as teaching-slide text or fill colors in this deck.
- Many diagram colors (`#000066`, `#FFFF99`, `#CDF1C5`, `#F1C7C7`,
  `#EFBFBF`, `#D1D1F0`, `#FF0000`, `#FFC000`, `#00FF99`) are local sRGB
  values, not theme tokens.

### Researcher color roles

These labels summarize repeated pairings. They are not declared names.

| Label | Typical pairing | Evidence |
| --- | --- | --- |
| Canvas | white ground, black text | all slides |
| Course chrome | `#990000` bar, white wordmark | all slides |
| Bullet accent | `#990000` Wingdings squares | 56 content slides |
| Data navy | `#000066` text and rules | hex tables, listings, addresses |
| Dimmed agenda | `#A6A6A6` / `#C0C0C0` | section-outline slides |
| Link | `#009999` underlined | slides 4, 35 |
| Changed / result bits | red text or `#CC0000` rules | shifts, addition traces |
| Mapping positive / negative | `#CDF1C5` / `#F1C7C7` | slides 37, 39 |
| Memory highlight | `#FFFF99` cells | byte-order and shift figures |
| Code panel | `#F2F2F2` | slides 46, 50, 64 |
| Warning | `#FFC000` banner, black text | slide 42 |
| Callout | `#C00000` fill, white text | slide 17 |

Local exceptions remain: bright `#FF0000` number lines, `#00FF99` analog
bands, `#00CCFF` cells, and several one-slide reds.

## Observed typography

### PPTX declared / resolved slide text

Character counts, slide-owned text only:

| Family | Characters |
| --- | --- |
| Calibri | 11,030 |
| Calibri Bold | 7,262 |
| Courier New Bold | 1,203 |
| Courier New | 933 |
| Monaco | 856 |
| Helvetica | 207 |
| Times | 185 |
| Arial Narrow | 69 |
| Courier New Bold Italic | 42 |
| Gill Sans MT / Condensed | 6 + 6 |

Sizes by characters: 20 pt 9,944; 24 pt 5,145; 18 pt 2,685; 36 pt 1,649;
12 pt 1,492; then 16, 14, 21, 32, 28.

Title placeholders resolve to Calibri Bold 36 pt black (1,614 characters).
Body level 1 is commonly Calibri Bold 24 pt. Body level 2 is commonly
Calibri 20 pt. Non-placeholder figure text is often 18 pt.

Italic appears on 417 slide characters. Superscript/subscript baselines
are present (`30000`, `-25000`, `-6000`).

### PDF painted fonts

| PDF font | Characters |
| --- | --- |
| Calibri | 16,742 |
| Calibri-Bold | 7,515 |
| CourierNewPS-BoldMT | 2,425 |
| TimesNewRomanPS-BoldMT | 975 |
| ArialMT | 295 |
| Wingdings-Regular | 277 |
| Arial-BoldMT | 261 |
| CourierNewPSMT | 244 |
| Calibri-Italic | 145 |
| Wingdings2 | 139 |
| Calibri-BoldItalic | 117 |
| TimesNewRomanPSMT | 115 |
| TimesNewRomanPS-ItalicMT | 99 |
| ArialNarrow | 47 |
| CourierNewPS-BoldItalicMT | 42 |
| SymbolMT | 33 |
| MicrosoftSansSerif | 12 |
| GillSansMT-Bold / Condensed | 6 + 6 |
| ArialNarrow-Bold | 6 |
| CambriaMath | 1 |

PDF sizes cluster at 20.04, 9.96, 24, 18, 12, and 36 pt. The 9.96 pt
cluster is the footer and page number. 20.04 pt is the PDF painting of
declared 20 pt text.

### PPTX versus PDF differences

| Topic | PPTX | PDF |
| --- | --- | --- |
| Monaco | 856 characters on slides 14–17 | not embedded; those pages use Courier New Bold |
| Hyperlink face | inherited minor theme font Calibri Bold | Calibri regular, `#009999`, underlined |
| Bullets | paragraph properties | Wingdings / Wingdings 2 glyphs in `#990000` |
| Wordmark | Times New Roman 12 pt bold white | TimesNewRomanPS-BoldMT 12 pt white |
| OLE / Excel / Equation | preview EMF + embedded objects | Arial, Times, Symbol, Cambria Math appear |
| 20 pt | 20.0 | 20.04 |

Gill Sans appears only as 12 gray characters, matching unused or residual
master text rather than the visible wordmark.

## Technical-content patterns

Observed, not declared as a named system:

- Hex / binary tables: navy `#000066` text and rules, bold mono or
  Calibri, white cells.
- Bit-vector figures: boxed cells, often white or light gray; changed
  bits in red.
- Memory rows: yellow `#FFFF99` payload cells, navy addresses.
- Signed/unsigned maps: yellow headers, green and pink value bands.
- Addition traces: navy operands, red results, occasional pink carry.
- C / assembly fragments: Courier New Bold, sometimes on `#F2F2F2`.
- Teaching arrows and grouping braces: `#CC0000` or black.
- Agenda slides: current item black, other items gray.

## Limitations

- One lecture deck cannot establish a course-wide language.
- OLE Word, Equation, and Excel objects are identified but not fully
  parsed; PDF painting is the cross-check for those slides.
- EMF/WMF/raster figures can contain colors that OOXML shape fills miss.
- The inheritance resolver covers the common path. Exotic effects,
  theme style matrices, and some East-Asian substitutions are out of
  scope.
- Character counts are not visual area. A 36 pt title and 10 pt footer
  are weighted by character count only.
- Bullet color statistics count paragraphs, not glyph ink area.
- White monospace runs exist in the PPTX (311 characters on slides 12,
  14, 16, 18, 63). Some align with visually empty example lines.
- No claim is made that every repeated pairing was an intentional
  semantic token.

## Traceability

| File | Contents |
| --- | --- |
| `data/pptx_declared.json` | Themes, masters, layouts |
| `data/pptx_slides.json` | Per-slide layout, master, counts |
| `data/pptx_runs.jsonl` | Resolved runs with slide and shape ids |
| `data/pptx_shapes.jsonl` | Shape fills, lines, boxes |
| `data/pptx_table_cells.jsonl` | Table cell fills |
| `data/pptx_statistics.json` | PPTX tallies |
| `data/pdf_*.json` | PDF fonts, page stats, tallies |
| `data/tokens.json` | Compact reuse labels derived from the above |
