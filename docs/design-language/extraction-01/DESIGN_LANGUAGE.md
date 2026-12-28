# CSAPP lecture design language — Extraction 01

Consumable extract from one Bits, Bytes, and Integers deck. Use this as
source evidence for later design work. Do not treat inferred labels as
author-declared rules. Do not modernize from this file alone.

Status labels:

- **Declared:** present in theme/master/slide XML
- **Observed:** measured in this deck
- **Inferred:** reuse label only

## Canvas and chrome

| Role | Value | Status |
| --- | --- | --- |
| Slide size | 4:3 | Declared |
| Background | `#FFFFFF` | Declared `bg1` / observed |
| Header bar | `#990000`, full width, ~0.25 in | Declared `accent1` / observed on 65/65 slides |
| Wordmark | Times New Roman Bold 12 pt `#FFFFFF` | Observed |
| Footer | Calibri ~10 pt `#000000` | Observed |
| Page number | Calibri Bold ~10 pt `#000000` | Observed |

Content slides use master 2. Slides 1–2 use master 1.

## Color

### Stable observed palette

| Hex | Use in this deck | Status |
| --- | --- | --- |
| `#FFFFFF` | Ground, inverse text, empty cells | Observed |
| `#000000` | Primary text and most rules | Observed |
| `#990000` | Header bar and bullets | Declared accent1 + observed |
| `#000066` | Hex tables, listings, addresses, diagram rules | Observed; **not** theme accent2 |
| `#009999` | Hyperlinks | Declared hlink + observed |
| `#A6A6A6` | Dimmed agenda text | Observed |
| `#C0C0C0` | Secondary dimmed agenda text | Declared lt2 on master 2 + observed |
| `#C00000` | Emphasis text; one callout fill | Observed |
| `#CC0000` | Annotation arrows, result highlighting | Observed |
| `#F2F2F2` | Code / listing panels, some tables | Observed |
| `#FFFF99` | Highlighted memory or table cells | Observed |
| `#CDF1C5` | Positive / same-range mapping cells | Observed |
| `#F1C7C7` | Negative / remapped mapping cells | Observed |
| `#EFBFBF` | Sign or carry cells | Observed |
| `#D1D1F0` | Lavender process boxes / cells | Observed |

### Local or infrequent

`#FF0000` number-line marks; `#FFC000` warning banner; `#00FF99` analog
bands; `#00CCFF` isolated cells; `#909090` example labels; `#7F7F7F`,
`#800000`, `#980002`, `#BFBFBF`, `#A8E799`, `#A2A2E1`, `#FF9999`.

### Declared but unused or displaced here

Theme `accent2 #333399`, `accent5 #CAAAAA`, `accent6 #2D2D8A`, and
`folHlink #99CC00` are declared. This deck’s data navy is `#000066`.

### Combinations worth keeping

- Black text on white
- White text on `#990000` or `#C00000`
- `#000066` text with `#000066` rules
- Black text on `#FFFF99`, `#F2F2F2`, `#CDF1C5`, `#F1C7C7`, `#EFBFBF`
- `#009999` underlined links on white
- Gray agenda text on white, with `#990000` bullets retained

## Typography

### Families

| Family | Role in this deck | Status |
| --- | --- | --- |
| Calibri Bold | Titles; many level-1 bullets | Declared major/minor on master 2 + observed |
| Calibri | Level-2 body, footer, many labels | Observed |
| Courier New Bold | Hex, binary, C, assembly, tables | Observed |
| Courier New | Some code / math fragments | Observed |
| Times New Roman Bold | Header wordmark | Observed |
| Times / Times New Roman | OLE/math painting in PDF | Observed in PDF |
| Arial | OLE/Excel/Equation painting | Observed in PDF |
| Wingdings / Wingdings 2 | Bullets | Declared + observed |
| Monaco | PPTX operator runs on slides 14–17 | Declared in PPTX; PDF substitutes Courier New Bold |

### Hierarchy observed on content slides

| Role | Face | Size | Weight | Color |
| --- | --- | --- | --- | --- |
| Slide title | Calibri Bold | 36 pt | Bold | `#000000` |
| Level-1 bullet text | Calibri Bold | 24 pt | Bold | `#000000` |
| Level-2 bullet text | Calibri | 20 pt | Regular | `#000000` |
| Figure / table text | Calibri or Courier New Bold | 16–18 pt typical | Often bold for data | `#000000` or `#000066` |
| Footer | Calibri | ~10 pt | Regular | `#000000` |
| Link | Calibri | 12 pt or 26 pt | Regular in PDF | `#009999` underlined |
| Dimmed agenda | Calibri / Calibri Bold | 20–24 pt | Matches level | `#A6A6A6` or `#C0C0C0` |

Title slides use larger Calibri Bold titles (36 pt) and Calibri subtitles.

### Other text attributes

- Italic: occasional, including some C/identifier emphasis
- Superscript: hex exponents and bit indices
- Underline: hyperlinks
- Bullets: Wingdings 2 filled square at level 1; Wingdings square at
  level 2; both `#990000` by default. Level 3 declared bullet is black.

## Technical content styles

Reuse these as observed lecture patterns, not as a new UI kit:

1. **Outline:** maroon square bullets, bold 24 pt heads, regular 20 pt children.
2. **Hex table:** navy header labels, navy or black mono digits, tight grid.
3. **Bit row:** equal cells, mono digits, red for changed or highlighted bits.
4. **Memory row:** navy addresses above yellow byte cells.
5. **Code panel:** light gray ground, Courier New Bold, navy or black.
6. **Mapping columns:** yellow headers, green and pink value bands.
7. **Callout / warning:** solid `#C00000` with white text, or `#FFC000` with black text.

## Reuse constraints

- Prefer observed values over unused theme swatches.
- Keep exceptions: not every red is `#990000`, and not every diagram uses
  the mapping greens and pinks.
- PDF is the presentation check when PPTX and PDF disagree, especially
  for Monaco, hyperlinks, bullets, and OLE figures.
- This extract covers color and type only. Spacing, motion, and a full
  figure grammar are not specified here.
- Later lectures may add or drop local colors. Re-extract before treating
  this as a complete CSAPP language.
