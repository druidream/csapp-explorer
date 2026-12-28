# CSAPP Design Language Validation 01

Cross-lecture validation of Extraction 01 against a second official CSAPP
lecture PDF. This is a research record, not a redesign. Extraction 01
originals are unchanged.

## Scope and sources

| Item | Value |
| --- | --- |
| Task | Color and typography cross-lecture validation |
| Validation source | `07-machine-procedures.pdf` |
| PDF SHA-256 | `8c666a4c5dc3239375d484b97ad1e52fd405d241044209a745fb7d3f3cdfa1d0` |
| PDF bytes | 2532852 |
| Page count | 54 |
| Canvas | 720 × 540 pt, 4:3 |
| PDF producer | Mac OS X 10.9.5 Quartz PDFContext |
| PDF creator | PowerPoint |
| PDF created | 2015-08-17 |
| Comparison baseline | Extraction 01, lecture `02-bits-bytes-ints` |
| Extraction 01 PDF SHA-256 | `d6f5445730020fe6e6d02e9d52179bd91687a456b76be325e35f78160b5f5ba3` |

The lecture 07 PPTX was supplied with the request. This round validates
against the PDF, as specified. The PPTX was not parsed. Theme XML,
declared masters, and authored hyperlink color therefore remain outside
this evidence set.

The source PDF is **not** stored in this repository. Page rasters used
for visual checks were kept outside the repository.

Existing CSAPP Explorer site styles were not used as research input.

## Method

1. Extract lecture 07 PDF fonts, sizes, text colors, fills, and page
   geometry independently.
2. Record chrome coverage: header bar, wordmark, page number.
3. Inspect representative rasters for semantic color roles.
4. Only then compare the independent observations with Extraction 01.
5. Classify each claim as Confirmed, Extended, Contradicted,
   Context-specific, or Unverified.

Declared PPTX rules from lecture 07 were not used to guide observation.

Re-run:

```sh
python3 docs/design-language/validation-01/scripts/run_validation.py \
  --pdf /path/to/07-machine-procedures.pdf
```

## Independent lecture 07 observations

These measurements were taken before comparison.

### Canvas and chrome

- 54/54 pages are 720 × 540 pt.
- Header bar `#990000` is present on 47 pages.
- Pages without a header bar: 2, 8, 10, 11, 12, 13, 16. Those pages also
  lack the wordmark.
- Page 1 wordmark: Times New Roman 12 pt white, 16 characters.
- Other header pages: Gill Sans 12 pt white.
- Footer: Calibri 10 pt black.
- Page numbers on pages 2–54: Arial Narrow Bold 10 pt black.
- Page 1 has no page number.

### Typography

Largest character counts:

| Face | Characters |
| --- | ---: |
| Calibri | 8671 |
| Courier New Bold | 5536 |
| Courier New | 3904 |
| Calibri Bold | 2771 |
| Gill Sans | 825 |
| Helvetica | 164 |
| Wingdings | 119 |
| Arial Narrow Bold | 98 |

Top combinations:

| Combination | Characters |
| --- | ---: |
| Courier New Bold 18 pt black | 4698 |
| Calibri 10 pt black | 4374 |
| Courier New 18 pt black | 3498 |
| Calibri 20 pt black | 2959 |
| Calibri Bold 36 pt black | 998 |
| Calibri Bold 24 pt black | 958 |
| Gill Sans 12 pt white | 736 |
| Courier New Bold 18 pt `#FF0000` | 675 |
| Calibri Bold 20 pt `#7F7F7F` | 460 |
| Calibri 24 pt `#262699` | 135 |

18 pt is the dominant size, mostly listings. The Calibri 36 / 24 / 20 / 10
pt ladder is present.

### Text colors

| Hex | Characters | Pages |
| --- | ---: | --- |
| `#000000` | 19417 | nearly all |
| `#FFFFFF` | 960 | header pages |
| `#FF0000` | 675 | 16, 33–38, 43–44, 47–52 |
| `#7F7F7F` | 478 | agenda pages 3, 7, 14, 17, 32, 45, 54 |
| `#990000` | 258 | bullets and some labels |
| `#A5A5A5` | 140 | call-chain pages 21–31 |
| `#262699` | 135 | stack-label pages 4, 5, 6, 20 |
| `#980002` | 92 | 9, 18, 39, 40 |
| `#C00000` | 14 | 39 |
| `#008000` | 5 | 33 |
| `#A6A6A6` | 4 | 29 |

`#000066` and `#009999` do not appear as text colors.

### Fills with semantic use

| Hex | Role observed on rasters | Pages |
| --- | --- | --- |
| `#F6F5BD` | Yellow C / caller panels and some stack frames | 36 pages |
| `#D6D6F4` | Lavender stack bodies and argument regions | 19 pages |
| `#D5F1CF` | Green callee / assembly panels | 22 pages |
| `#CCFFCC` | Green callee panels on early data-flow pages | 8, 10–13, 16 |
| `#FFFEB2` | Yellow live stack frames | 21–31 |
| `#CBCCF3` | Lavender prior stack regions | 20–31 |
| `#A5A5A5` | Gray inactive call-chain nodes | 21–31 |
| `#DECBCB` / `#EFE7E7` | Pink / beige register-table rows | 33, 35–38, 47–52 |
| `#CDF1C5` / `#F1C7C7` | Green / pink procedure or frame fills | several stack and register pages |
| `#F2F2F2` | Gray diagram panel, not a code listing ground | 32, 54 |
| `#D1D1F0` | Lavender register boxes | 41, 42 |

### Visual role notes

- Page 3 agenda: current item black, inactive items gray, maroon bullets.
- Pages 2, 8, 10, 16: yellow caller / C panels and green callee / assembly
  panels; red marks current comments, arguments, or instructions.
- Pages 4–6: navy stack labels, lavender stack body, dark-red arrows.
- Pages 21–31: live frames colored by procedure; inactive call-chain nodes
  gray; current-call arrow red.
- Pages 20, 32, 54: stack-frame diagrams with lavender saved/local regions
  and gray optional regions.
- Pages 33, 47: maroon table header, pink rows, red highlighted registers
  or statements.
- Pages 41–42: register colors follow ABI role.

## Comparison with Extraction 01

Extraction 01 was produced from lecture 02 PPTX + PDF. Lecture 02 PDF was
Acrobat PDFMaker 25, created 2025-08-25. Lecture 07 PDF is a 2015 Quartz
export. Some differences may be lecture content, exporter, or both.

Shared text colors: `#000000`, `#FFFFFF`, `#990000`, `#7F7F7F`, `#980002`,
`#C00000`, `#FF0000`, `#A6A6A6`.

Lecture 07 only: `#262699`, `#A5A5A5`, `#008000`.

Lecture 02 only: `#000066`, `#009999`, `#C0C0C0`, `#CC0000`, `#800000`,
`#909090`, `#BFBFBF`.

Finding counts: Confirmed 14, Contradicted 7, Extended 3, Context-specific
5, Unverified 4. Full records are in `data/comparison.json`.

### Confirmed

These Extraction 01 claims have cross-lecture support.

| Claim | Lecture 07 evidence |
| --- | --- |
| 4:3, 720 × 540 pt canvas | 54/54 pages |
| White ground | Dominant ground on rasters and fills |
| Maroon header `#990000` when chrome is present | 47/54 pages |
| Footer Calibri ~10 pt black | 4374 chars |
| Title Calibri Bold 36 pt black | 998 chars |
| Level-1 Calibri Bold 24 pt black | 958 chars |
| Level-2 Calibri 20 pt black | 2959 chars |
| Calibri title / L1 / L2 / footer hierarchy | Top combinations |
| Maroon Wingdings-style bullets | `#990000` Wingdings and Wingdings2 |
| Dimmed agenda role | Gray inactive items; maroon bullets retained |
| Courier New / Courier New Bold for C and assembly | Largest listing combinations, mostly 18 pt |
| Figure / listing text around 18 pt | 10289 chars at 18 pt |
| Lavender fills for stack or process regions | `#D6D6F4`, `#CBCCF3`, `#D1D1F0` |
| Red as highlight / annotation | `#FF0000`, `#C00000`, `#980002` |

The explanatory core of Extraction 01 still holds: white field, maroon
chrome accent, Calibri hierarchy, Courier listings, grayed inactive
outline items, lavender diagram regions, and red emphasis.

### Extended

These observations add design language without overturning a role.

| Addition | Evidence |
| --- | --- |
| Diagram navy `#262699` labels stack pointer / top / bottom | Pages 4, 5, 6, 20; Calibri 24 pt |
| `#CDF1C5` and `#F1C7C7` recur outside integer mapping columns | Procedure frames and register diagrams |
| Nearby fill hexes form a family rather than one exact swatch | `#F6F5BD` / `#FFFEB2`, `#D5F1CF` / `#CCFFCC`, `#D6D6F4` / `#CBCCF3`, `#DECBCB` / `#EFE7E7` |

`#262699` occupies the same diagram-label neighborhood as lecture 02
`#000066`, but it is a different hex and is not used as a listing color
here.

### Contradicted

These Extraction 01 statements do not hold as course-wide rules.

| Extraction 01 claim | Lecture 07 contradiction |
| --- | --- |
| Header bar on every slide | Missing on pages 2, 8, 10–13, 16 |
| Wordmark is Times New Roman Bold 12 pt | Page 1 Times New Roman regular; other header pages Gill Sans; Bold face absent |
| Page number is Calibri Bold ~10 pt | Arial Narrow Bold 10 pt on pages 2–54 |
| Data / listing navy is `#000066` | `#000066` absent; listings mostly black; diagram labels `#262699` |
| Dimmed agenda hex is `#A6A6A6` or `#C0C0C0` | Dominant dimmed agenda color is `#7F7F7F` |
| Code panels use `#F2F2F2` | C / assembly panels are yellow or green; `#F2F2F2` is a gray diagram panel on 32 and 54 |
| `#FF0000` is local or infrequent | 675 chars on 14 pages, used for current instructions, comments, and C conditions |

These contradictions limit how far Extraction 01 can be reused as a
complete course language. They do not erase the confirmed chrome and
hierarchy.

### Context-specific

These styles belong to Machine-Level Procedures content.

| Style | Role in this lecture |
| --- | --- |
| Yellow caller / C panels and green callee / assembly panels | Procedure identity and source vs machine view |
| Register-role colors | Return, arguments, caller-saved, callee-saved, `%rbp`, `%rsp` |
| Stack-frame colors | Live frames, saved/local regions, optional regions, inactive frames |
| Maroon-header register tables with pink rows | ABI / register-use tables |
| Green data-flow arrows | Argument and return movement on early example pages |

Lecture 02 mapping greens and pinks should not be rewritten as this
procedure grammar, and this procedure grammar should not be treated as
the integer-lecture mapping grammar.

### Unverified

| Item | Why evidence is insufficient |
| --- | --- |
| Hyperlink color `#009999` | No link color or link text observed in this PDF |
| Theme-declared accents, masters, and authored fonts | PDF has no theme XML |
| Monaco-to-Courier substitution | Authored PPTX faces were not parsed this round |
| Exact fill-hex identity across lectures | Exporters differ; nearby yellows, greens, lavenders, and pinks may be rounding or authored variants |
| Whether Gill Sans wordmark and Arial Narrow page numbers are authored or Quartz substitutions | PDF font names alone cannot separate authoring from export |

## Semantic consistency of shared colors

| Color | Lecture 02 role | Lecture 07 role | Consistency |
| --- | --- | --- | --- |
| `#FFFFFF` | Ground and inverse text | Same | Consistent |
| `#000000` | Primary text | Same | Consistent |
| `#990000` | Header and bullets | Header, bullets, some table headers | Consistent accent |
| `#7F7F7F` | Minor gray in lecture 02 | Dominant dimmed agenda text | Role overlaps; lecture 02 used other grays more |
| `#C00000` / `#980002` | Emphasis and callouts | Dark-red labels, arrows, register names | Consistent emphasis family |
| `#FF0000` | Infrequent marks | Current instruction / condition highlight | Same highlight family, much higher use |
| `#A6A6A6` | Dimmed agenda | Almost unused | Role moved to `#7F7F7F` |
| `#000066` | Data navy | Absent | Not consistent as a course token |
| `#009999` | Hyperlinks | Absent | Unverified here |
| Yellow fills | Highlighted cells | Code panels and live frames | Related highlight family, different objects |
| Green fills | Positive mapping | Callee panels, callee-saved registers | Related “other / safe / second party” family, different objects |
| Pink fills | Negative mapping / sign | Return registers, `%rsp`, some frames | Related contrast family, different objects |
| Lavender fills | Process boxes / cells | Stack and argument regions | Consistent diagram-region role |

Shared chromatic families recur. Exact hex identity and exact object
binding do not.

## Explanatory power of Extraction 01

Extraction 01 explains lecture 07 well for:

- canvas, ground, and maroon accent
- Calibri hierarchy and Courier listings
- outline bullets and dimmed agenda behavior
- lavender diagram regions and red emphasis

It explains lecture 07 poorly for:

- missing chrome on figure-heavy pages
- wordmark and page-number faces
- listing color
- code-panel ground
- procedure, stack, and register color grammar
- the dominant highlight red

New lecture 07 styles fall into three groups:

1. **Local exceptions:** missing header on seven figure pages; page 1
   Times wordmark versus Gill Sans elsewhere.
2. **Content-domain expression:** yellow/green procedure panels, ABI
   register colors, stack-frame fills, gray inactive call chains.
3. **Substantive gaps in Extraction 01:** treating lecture 02 chrome
   faces, `#000066`, `#F2F2F2` code panels, and infrequent `#FF0000` as
   course-wide rules.

## PDF evidence limits

- No theme, master, or layout XML. Declared versus observed cannot be
  separated for lecture 07.
- Font names are painted names. Gill Sans, Arial Narrow, Helvetica, and
  Times New Roman regular may be authored or substituted.
- Helvetica appears with the same sizes and counts as some Wingdings
  bullets, so bullet identity is partly a PDF painting artifact.
- Hyperlink color is not recoverable if the PDF paints links as ordinary
  text or omits links.
- Fill hex values can shift with exporter color conversion. Lecture 02
  and lecture 07 PDFs were produced by different tools eight years apart.
- OLE / EMF figures may paint extra faces and colors that are not slide
  text runs.
- pypdf reported ignored wrong-pointing objects; extraction still
  completed for all 54 pages.
- Visual notes cover representative pages, not a pixel audit of every
  figure.

## Design Language revision suggestions

Do not apply these to Extraction 01 until Maintainer Review.

1. Keep Confirmed items as the current cross-lecture core: white ground,
   `#990000` accent, Calibri 36 / 24 / 20 / 10 hierarchy, Courier
   listings, maroon bullets, dimmed inactive outline items, lavender
   diagram regions, red emphasis.
2. Restate the header as default chrome, present on most content slides,
   absent on some figure-heavy pages.
3. Record wordmark and page-number faces as lecture- or exporter-specific
   until a same-exporter pair is compared.
4. Demote `#000066` from course-wide data navy to a lecture 02 observed
   navy. Add lecture 07 `#262699` as a diagram-label navy.
5. Keep `#F2F2F2` code panels as a lecture 02 pattern. Add yellow/green
   caller-callee panels as a procedures pattern.
6. Promote `#FF0000` to a recurring highlight color, alongside darker
   reds `#C00000` and `#980002`.
7. Define dimmed agenda as a gray role, with lecture-specific hex values.
8. Treat yellow / green / pink / lavender as families with nearby hex
   variants, not as single mandatory swatches.
9. Add a procedures color grammar as Context-specific, separate from the
   integer mapping grammar.
10. Leave hyperlink `#009999`, theme accents, and Monaco substitution
    Unverified for lecture 07.
11. Prefer a later PPTX parse, or a same-exporter PDF pair, before
    locking chrome faces and exact fill hexes.

## Artifacts

- `data/pdf_sources.json` — hash, metadata, page boxes
- `data/pdf_page_fonts.json`, `data/pdf_pages.json`, `data/pdf_statistics.json`
- `data/page_chrome.json` — header, wordmark, page number, fill coverage
- `data/independent_observations.json` — pre-comparison record
- `data/comparison.json` — classified findings and revision suggestions
- `scripts/` — reproducible extract and compare

## Boundaries kept

- Extraction 01 files were not modified.
- The website was not modified.
- No visual redesign was produced.
- Lecture PPTX / PDF files were not copied into the repository.
