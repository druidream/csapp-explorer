# CSAPP Design Language Foundation

Consolidation 01. Color and typography from three official lecture
decks. This file is self-contained. Downstream work can consume it
without reading the earlier research reports.

This is a research foundation, not a production token set and not a
redesign. Patterns from three lectures are not mandatory rules.

## How to read this document

| Label | Meaning |
| --- | --- |
| **Observed** | Measured in one or more source lectures |
| **Induced** | A research grouping or cross-lecture reading |
| **Suggested** | Advice for later design work; not a rule |

Coverage is recorded as lectures `02`, `07`, and `17`.

| Lecture | Topic | Research record |
| --- | --- | --- |
| 02 | Bits, Bytes, and Integers | Extraction 01 |
| 07 | Machine-Level Procedures | Validation 01 |
| 17 | Virtual Memory: Concepts | Validation 02 |

Source PPTX/PDF files are not stored here. Evidence pointers are in
`data/evidence_index.json`. Structured values are in `data/colors.json`
and `data/typography.json`. Visual specimens are in
`showcase/index.html`.

## Sample and limits

Three lectures, 158 PDF pages. Lecture 02 also had a PPTX parse.
Lectures 07 and 17 were validated from PDF only.

Lecture 02 PDF: Acrobat PDFMaker 25, 2025. Lectures 07 and 17 PDFs:
Quartz/PowerPoint, 2015. Some chrome and hex differences may be
lecture content, exporter, or both. Lectures 07 and 17 share Quartz
and still disagree on wordmark face and header coverage, so exporter
alone does not explain every difference.

Unverified items stay unverified. Nearby PDF hexes are kept as
separate observed values.

## Visual Identity

Induced reading: the three lectures share a recognizable chrome and
type system. Several chrome details vary.

### Stable observed features

| Feature | Observed value | Coverage |
| --- | --- | --- |
| Canvas | 4:3, PDF 720 × 540 pt | 02, 07, 17 |
| Ground | `#FFFFFF` | 02, 07, 17 |
| Primary text | `#000000` | 02, 07, 17 |
| Header bar | `#990000`, full width | 02, 07, 17 as default chrome |
| Header wordmark | white, 12 pt | 02, 07, 17 |
| Footer citation | Calibri about 10 pt `#000000` | 02, 07, 17 |
| Title | Calibri Bold 36 pt `#000000` | 02, 07, 17 |
| Level-1 text | Calibri Bold 24 pt `#000000` | 02, 07, 17 |
| Level-2 text | Calibri 20 pt `#000000` | 02, 07, 17 |
| Bullets | `#990000`, Wingdings-style | 02, 07, 17 |
| Inactive agenda | gray text; maroon bullets retained | 02, 07, 17 |

### Observed variants

| Feature | Lecture 02 | Lecture 07 | Lecture 17 |
| --- | --- | --- | --- |
| Header coverage | 65/65 | 47/54; absent on pages 2, 8, 10–13, 16 | 39/39 |
| Wordmark face | Times New Roman Bold | Page 1 Times New Roman; other header pages Gill Sans | Times New Roman Bold |
| Page-number face | Calibri Bold ~10 pt | Arial Narrow Bold 10 pt | Arial Narrow Bold 10 pt |
| Title-slide page number | not isolated as a cross-lecture fact | absent on page 1 | present on page 1 |
| Agenda gray | mainly `#A6A6A6` / `#C0C0C0` | mainly `#7F7F7F` | mainly `#7F7F7F` |

Suggested: treat the white canvas, maroon default header, white
wordmark, Calibri hierarchy, maroon bullets, and footer as the
identity core. Keep the variants. Do not collapse wordmark or
page-number faces into one required family.

## Shared Visual Vocabulary

Induced reading: lectures reuse a set of colors and fills. Reuse is
not evidence of one fixed meaning.

### Identity and text colors

Keep each hex. Do not merge these into one token.

| Hex | Observed uses | Coverage |
| --- | --- | --- |
| `#FFFFFF` | Ground; inverse header text | 02, 07, 17 |
| `#000000` | Primary text and most rules | 02, 07, 17 |
| `#990000` | Header, bullets; some terms and table headers | 02, 07, 17 |
| `#000066` | Hex tables, listings, addresses, diagram rules; lecture 17 PTE values and strokes | 02, 17 |
| `#262699` | Stack-diagram labels | 07 |
| `#009999` | Hyperlinks | 02; unverified elsewhere |
| `#C00000` | Emphasis text; lecture 02 callout fill; lecture 17 italic terms | 02, 07, 17 |
| `#CC0000` | Annotation arrows, changed bits | 02 |
| `#FF0000` | Sparse marks on 02 and 17; major instruction/condition highlight on 07 | 02, 07, 17 |
| `#980002` | Dark-red arrows or labels | 02, 07 |
| `#7F7F7F` | Dimmed agenda; some diagram labels | 02, 07, 17 |
| `#A6A6A6` | Dimmed agenda | 02; rare on 07 |
| `#C0C0C0` | Secondary dimmed agenda; some fills | 02, 17 |
| `#A5A5A5` | Inactive call-chain text | 07 |
| `#595959` | Page-table captions and italic diagram titles | 17 |
| `#003300` | Main-memory diagram labels | 17 |
| `#008000` | Data-flow arrows | 07 |

`#000066` and `#262699` share a navy neighborhood of use. Their RGB
distance is about 74. They are not one swatch.

`#7F7F7F` and `#A6A6A6` are both dimming grays. Their RGB distance is
about 68. They are not one swatch.

### Color families

Induced: nearby pale fills form provisional families. Members stay
listed separately. Exact authored identity of nearby PDF hexes is
unverified, especially `#D6D6F4` versus `#D6D6F5` at distance 1.0.

#### Pale green

| Hex | Lectures | Example observed uses |
| --- | --- | --- |
| `#CDF1C5` | 02, 07 | Mapping cells; some procedure/frame fills |
| `#D5F1CF` | 07, 17 | Callee panels; Yes permissions; allocated pages |
| `#CCFFCC` | 07 | Early callee / assembly panels |
| `#DBF2DA` | 17 | Nearby green diagram fills |
| `#A8E799` | 02 | Local green variant |

#### Pale pink

| Hex | Lectures | Example observed uses |
| --- | --- | --- |
| `#F1C7C7` | 02, 07, 17 | Mapping cells; procedure/register fills; No permissions; null PTEs |
| `#EFBFBF` | 02 | Sign or carry cells |
| `#DECBCB` / `#EFE7E7` | 07 | Register-table rows |
| `#F6D2D2` | 17 | Nearby pink diagram fills |
| `#FFCCCC` / `#FFB8B8` / `#FF9999` | 02 or 07 | Local pink variants |

#### Pale yellow

| Hex | Lectures | Example observed uses |
| --- | --- | --- |
| `#FFFF99` | 02 | Highlighted memory or table cells |
| `#F6F5BD` | 07, 17 | Caller / C panels; live frames; read-only segment; gaps |
| `#FFFEB2` | 07 | Live stack frames |

`#FFFF99` and `#F6F5BD` are related but farther apart than the other
pale-yellow pair.

#### Pale lavender

| Hex | Lectures | Example observed uses |
| --- | --- | --- |
| `#D1D1F0` | 02, 07 | Process boxes; some register boxes |
| `#D6D6F4` | 07 | Stack bodies and argument regions |
| `#CBCCF3` | 07 | Prior stack regions |
| `#D6D6F5` / `#DEDFF5` | 17 | Nearby lavender diagram fills |
| `#A3A3E0` / `#A2A2E1` | 02 | Local lavender variants |

#### Saturated lavender

| Hex | Lectures | Example observed uses |
| --- | --- | --- |
| `#ADADEB` | 17 | Cached, valid, or mapped pages |
| `#8484E0` | 07 | Local stronger lavender |

`#ADADEB` is the lecture 17 lavender workhorse. Its distance from
`#D1D1F0` is about 51. Keep it separate from the pale lavender group.

#### Light gray fills

| Hex | Lectures | Example observed uses |
| --- | --- | --- |
| `#F2F2F2` | 02, 07, 17 | Lecture 02 code panels; lecture 07 gray diagram panels; lecture 17 unused cells and chip panel |
| `#F5F5F5` / `#EBEBEB` / `#E6E6E6` | 17 | Nearby light-gray diagram fills |
| `#D9D9D9` / `#D8D8D8` | 07, 17 | Invalid PTE rows; gray call-chain panel |
| `#C0C0C0` / `#BFBFBF` | 02, 17 | Mid-gray fills |

`#F2F2F2` recurs. Its lecture 02 code-panel role does not.

### Local colors

Observed, not promoted to shared vocabulary:

- Lecture 02: `#FFC000` warning banner; `#00FF99` analog bands;
  `#00CCFF` isolated cells; `#909090` example labels; `#800000`;
  `#BFBFBF` text
- Lecture 02 theme declarations unused as observed data colors:
  accent2 `#333399`, accent5 `#CAAAAA`, accent6 `#2D2D8A`,
  folHlink `#99CC00`

Suggested: prefer observed lecture values over unused theme swatches.
When a family is useful, keep the member hex that the source lecture
actually used.

## Contextual Encoding

Observed: the same vocabulary binds to different teaching objects.
These bindings are lecture-local. They are not global semantics.

### Lecture 02 — integers and representation

| Encoding | Observed combination |
| --- | --- |
| Hex table | `#000066` labels and rules; Courier digits |
| Bit row | equal cells; red for changed bits |
| Memory row | `#000066` addresses; `#FFFF99` byte cells |
| Code panel | `#F2F2F2` ground; Courier New Bold; navy or black |
| Mapping columns | yellow headers; `#CDF1C5` and `#F1C7C7` bands |
| Sign / carry | `#EFBFBF` cells |
| Callout / warning | `#C00000` with white text, or `#FFC000` with black text |
| Number line | local `#FF0000` marks |

### Lecture 07 — procedures, stack, registers

| Encoding | Observed combination |
| --- | --- |
| Caller / C listing | yellow `#F6F5BD` panel; Courier |
| Callee / assembly listing | green `#D5F1CF` or `#CCFFCC` panel; Courier |
| Current instruction or condition | `#FF0000` text |
| Stack frame | lavender saved/local regions; gray optional regions |
| Call chain | gray inactive nodes; colored live frames |
| Register roles | pink return / `%rsp`; lavender arguments / `%rbp`; yellow caller-saved; green callee-saved |
| Register table | maroon header; pink or beige rows |
| Data flow | green arrows |

### Lecture 17 — virtual memory

| Encoding | Observed combination |
| --- | --- |
| Cached / valid / mapped pages | `#ADADEB` |
| Page-table values and rules | `#000066` |
| Invalid PTE rows | gray `#D9D9D9` |
| Null PTEs | `#F1C7C7` |
| Permission Yes / No | `#D5F1CF` / `#F1C7C7` |
| CPU / PTBR | `#F1C7C7` |
| MMU | `#D5F1CF` |
| Main-memory labels | `#003300` |
| Linux address space | pink kernel; green stack/heap/libraries; lavender data; yellow text; gray unused/gaps |
| Defined terms | Calibri Bold Italic, often `#C00000` |
| Diagram captions | `#595959` |

Suggested: if a later task teaches one of these topics, reuse that
lecture’s encoding. Do not assign “green means success” or “lavender
means stack” as a course-wide rule.

## Typography

### Stable observed hierarchy

| Role | Face | Size | Weight | Color | Coverage |
| --- | --- | --- | --- | --- | --- |
| Slide title | Calibri Bold | 36 pt | Bold | `#000000` | 02, 07, 17 |
| Level-1 text | Calibri Bold | 24 pt | Bold | `#000000` | 02, 07, 17 |
| Level-2 text | Calibri | 20 pt | Regular | `#000000` | 02, 07, 17 |
| Footer | Calibri | ~10 pt | Regular | `#000000` | 02, 07, 17 |
| Dimmed agenda | Calibri or Calibri Bold | matches level | matches level | lecture gray | 02, 07, 17 |

Title slides use a large Calibri Bold title and Calibri subtitle.

### Font roles and variants

| Role | Observed faces | Notes |
| --- | --- | --- |
| Outline and body | Calibri, Calibri Bold | Stable |
| Defined terms, some diagram labels | Calibri Bold Italic, Calibri Italic | Especially frequent on lecture 17 |
| Hex, C, assembly, addresses | Courier New Bold, Courier New | Dominant on 02 and 07; rare on 17 |
| Header wordmark | Times New Roman Bold; Gill Sans; Times New Roman | See identity variants |
| Page number | Calibri Bold; Arial Narrow Bold | Lecture 02 PDF vs Quartz PDFs |
| Bullets | Wingdings, Wingdings 2 | PDF also paints Helvetica at the same sizes |
| Figure / table text | Calibri or Courier | Often 14–18 pt; lecture 17 diagrams often 14–16 pt |
| Listing text | Courier about 18 pt | Lectures 02 and 07 |

Lecture 02 PPTX declares Calibri Bold as major/minor latin on the
content master. Lectures 07 and 17 have no theme parse in this
foundation.

### Source versus rendered differences

| Item | Source observation | Rendered observation |
| --- | --- | --- |
| Lecture 02 Monaco | PPTX operator runs on slides 14–17 | PDF paints Courier New Bold |
| Lecture 02 hyperlinks | PPTX theme `hlink #009999` | PDF shows `#009999` underlined links |
| Bullets | Wingdings families | PDF may also record Helvetica substitutes |
| Lecture 02 footer size | about 10 pt | PDF paints about 9.96 pt |
| Lecture 02 body size | 20 pt | PDF paints about 20.04 pt |
| Wordmark / page number | authored face unverified on 07 and 17 | PDF painted names as listed above |

Suggested: when PPTX and PDF disagree, treat the PDF as the
presentation check for painted appearance, and keep the PPTX as the
authored-source check where it exists.

### Other text attributes

- Italic: occasional on lecture 02; common on lecture 17 for defined
  terms and diagram labels
- Superscript: hex exponents and bit indices on lecture 02
- Underline: lecture 02 hyperlinks
- Three outline levels: observed on lecture 17; lecture 02 declared a
  black level-3 bullet

## Representative combinations

Observed pairings worth keeping as specimens, not as a UI kit:

- Black text on white
- White text on `#990000`
- Gray agenda text on white, maroon bullets retained
- `#000066` text with `#000066` rules, where that navy is in use
- Black text on pale yellow, green, pink, lavender, or `#F2F2F2`
- Courier listings in black, navy, or lecture-07 `#FF0000`
- Lecture 02 `#009999` underlined links on white

## Exceptions, boundaries, unverified

### Known exceptions

- Lecture 07 omits header chrome on seven figure-heavy pages
- Lecture 07 wordmark is not Times Bold on most header pages
- Lecture 07 and 17 page numbers are not Calibri Bold
- Lecture 07 listings are mostly black, not `#000066`
- Lecture 07 code panels are yellow or green, not `#F2F2F2`
- Lecture 07 uses `#FF0000` as a major highlight
- Lecture 17 uses `#F2F2F2` for unused cells, not code panels
- Not every red is `#990000`
- Not every diagram uses the lecture 02 mapping greens and pinks

### Evidence boundaries

- Three lectures only
- Lectures 07 and 17: PDF only; no theme XML
- Two PDF exporters
- Visual checks used representative pages, not a pixel audit of every
  figure
- OLE/EMF figures may paint extra faces and colors
- This foundation covers color and type only

### Unverified

- Hyperlink `#009999` outside lecture 02
- Theme-declared values for lectures 07 and 17
- Authored versus painted chrome faces on lectures 07 and 17
- Monaco substitution outside lecture 02
- Exact authored identity of nearby PDF fill hexes
- Whether `#000066` and `#262699` belong to one navy family
- Whether `#ADADEB` is the same swatch as `#D1D1F0`

## Downstream suggestions

These are suggestions, not rules.

1. Consume this file, the JSON data, and the showcase. The earlier
   reports remain the audit trail.
2. Keep observed hexes and variants. Do not merge families into one
   required swatch.
3. Keep contextual encodings lecture-local unless a later lecture
   repeats the same binding.
4. Use the identity core for chrome and type. Record chrome variants
   instead of forcing one face.
5. Prefer observed values over unused theme swatches.
6. Do not modernize, restyle, or treat this foundation as a production
   CSS token set.
7. Re-check later lectures before treating any three-lecture pattern as
   course-wide.

## Out of scope

Spacing, motion, a full figure grammar, website styling, and
Consumption are not specified here.
