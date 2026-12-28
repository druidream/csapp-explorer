# CSAPP Design Language Validation 02

Cross-lecture validation of Extraction 01 and Validation 01 against a
third official CSAPP lecture PDF. This is a research record, not a
redesign and not Consolidation. Earlier research originals are unchanged.

## Scope and sources

| Item | Value |
| --- | --- |
| Task | Color and typography cross-lecture validation |
| Validation source | `17-vm-concepts.pdf` |
| PDF SHA-256 | `e2a4b91655e4c057958119efc1d4a30c70aec2791f9f7554a618987a19a289b4` |
| PDF bytes | 282874 |
| Page count | 39 |
| Canvas | 720 × 540 pt, 4:3 |
| PDF producer | Mac OS X 10.9.5 Quartz PDFContext |
| PDF creator | PowerPoint |
| PDF created | 2015-10-27 |
| Visible title | Virtual Memory: Concepts, 17th Lecture, Oct. 27, 2015 |
| Comparison baselines | Extraction 01 lecture 02; Validation 01 lecture 07 |

The lecture 17 PPTX was supplied with the request. This round validates
against the PDF, following Validation 01. The PPTX was not parsed.

The source PDF is **not** stored in this repository. Page rasters used
for visual checks were kept outside the repository.

Existing CSAPP Explorer site styles were not used as research input.

The extra questions for this round — Visual Identity, Shared Visual
Vocabulary, Contextual Encoding, Color Families, and universality versus
rule negation — were treated as hypotheses. They were not assumed.

## Method

1. Extract lecture 17 PDF fonts, sizes, text colors, fills, strokes, and
   page geometry independently.
2. Record chrome coverage: header bar, wordmark, page number.
3. Inspect representative rasters for semantic color roles.
4. Only then compare with Extraction 01 and Validation 01.
5. Classify each claim as Confirmed, Extended, Contradicted,
   Context-specific, or Unverified.
6. Test the five hypotheses against the three-lecture evidence.
7. Write a pre-Consolidation summary. Do not consolidate.

Re-run:

```sh
python3 docs/design-language/validation-02/scripts/run_validation.py \
  --pdf /path/to/17-vm-concepts.pdf
```

## Independent lecture 17 observations

These measurements were taken before comparison.

### Canvas and chrome

- 39/39 pages are 720 × 540 pt.
- Header bar `#990000` is present on 39/39 pages.
- Wordmark: Times New Roman Bold 12 pt white on 39/39 pages.
- Footer: Calibri 10 pt black.
- Page numbers on pages 1–39: Arial Narrow Bold 10 pt black.
- Page 1 shows page number 1.

### Typography

Largest character counts:

| Face | Characters |
| --- | ---: |
| Calibri Bold | 7287 |
| Calibri | 7150 |
| Calibri Bold Italic | 1256 |
| Times New Roman Bold | 624 |
| Arial Narrow Bold | 328 |
| Helvetica | 136 |
| Wingdings 2 | 76 |
| Courier New Bold | 65 |
| Wingdings | 59 |
| Calibri Italic | 58 |
| Courier New | 9 |

Top combinations:

| Combination | Characters |
| --- | ---: |
| Calibri 20 pt black | 3696 |
| Calibri 10 pt black | 3159 |
| Calibri Bold 24 pt black | 1896 |
| Calibri Bold 16 pt black | 1103 |
| Calibri Bold 14 pt black | 933 |
| Calibri Bold 36 pt black | 892 |
| Calibri Bold 16 pt `#595959` | 808 |
| Times New Roman Bold 12 pt white | 624 |
| Calibri Bold 24 pt `#7F7F7F` | 513 |
| Calibri Bold 14 pt `#000066` | 448 |

This lecture is outline- and diagram-heavy. Courier is rare. Calibri
Bold Italic is common for defined terms and diagram labels. Figure text
often sits at 14–16 pt rather than 18 pt.

### Text colors

| Hex | Characters | Pages |
| --- | ---: | --- |
| `#000000` | 13159 | 1–39 |
| `#595959` | 1160 | 10–17 |
| `#7F7F7F` | 962 | agenda and some diagrams |
| `#FFFFFF` | 670 | 1–39 |
| `#000066` | 449 | 10–17, 22 |
| `#990000` | 417 | bullets and some terms |
| `#003300` | 120 | 3, 4, 20, 21, 36 |
| `#C00000` | 91 | 9–12, 18, 32 |
| `#FF0000` | 23 | 16 |

`#009999` and `#262699` do not appear as text colors.

### Fills and strokes

| Hex | Count | Role observed on rasters |
| --- | ---: | --- |
| `#ADADEB` | 202 | Cached, valid, or mapped pages |
| `#000066` | 157 fills; many strokes | Page-table values and diagram rules |
| `#D5F1CF` | 60 | MMU, Yes permissions, allocated pages, VPN/PPN fields |
| `#F1C7C7` | 48 | CPU, PTBR, No permissions, null PTEs |
| `#F2F2F2` | 44 | Unused or unallocated cells; CPU-chip panel |
| `#D9D9D9` | 34 | Invalid PTE rows |
| `#D6D6F5` / `#DEDFF5` | 13 / 6 | Nearby lavender diagram fills |
| `#F6F5BD` | 8 | Read-only segment and unallocated gaps |
| `#DBF2DA` | 14 | Nearby green diagram fills |
| `#C0C0C0` | 20 | Gray diagram fills on pages 3, 4, 38 |

Navy `#000066` is also a major stroke color: 400 rect strokes, 59 lines,
162 curves.

### Visual role notes

- Page 2 agenda: current item black, inactive items gray, maroon bullets.
- Pages 3–4: pink CPU, green MMU, gray selected memory cells, dark-green
  memory labels.
- Page 8: dark-red italic defined terms; lavender cached pages.
- Page 9: three outline levels; dark-red italic `10x` and `10,000x`.
- Pages 10 and 16: navy page-table diagrams; gray invalid rows; lavender
  valid or cached rows.
- Page 16: bright-red key-point line.
- Page 18 and 32: dark-red italic defined terms.
- Page 22: Linux address space with pink, green, lavender, yellow, and
  gray segments.
- Page 24: green Yes, pink No, lavender mapped addresses.
- Page 28: pink PTBR, green and lavender address fields, maroon callout.
- Pages 36–37: yellow and green table levels; pink null PTEs; yellow gaps.

## Comparison with Extraction 01 and Validation 01

Lecture 17 PDF is Quartz/PowerPoint 2015, the same exporter family as
lecture 07. Lecture 02 PDF is Acrobat PDFMaker 2025.

Text colors shared by all three lectures: `#000000`, `#FFFFFF`,
`#990000`, `#7F7F7F`, `#C00000`, `#FF0000`.

Lecture 17 and lecture 02 only: `#000066`.

Lecture 17 only: `#003300`, `#595959`.

Finding counts: Confirmed 19, Contradicted 6, Extended 5,
Context-specific 5, Unverified 5. Full records are in
`data/comparison.json`.

### Confirmed

| Claim | Lecture 17 evidence |
| --- | --- |
| 4:3, 720 × 540 pt canvas | 39/39 pages |
| White ground | Rasters and dominant fills |
| Maroon header `#990000` | 39/39 pages |
| Header as default chrome | Present on every page, including the title |
| Times New Roman Bold 12 pt white wordmark | 39/39 pages |
| Footer Calibri ~10 pt black | 3159 chars |
| Title / L1 / L2 Calibri hierarchy | 36 / 24 / 20 pt top combinations |
| Maroon Wingdings-style bullets | Wingdings and Wingdings2 in `#990000` |
| Dimmed agenda role | Page 2; `#7F7F7F` inactive items |
| `#7F7F7F` as a dimmed-agenda gray | Matches lecture 07 more than lecture 02 |
| `#000066` as a data/diagram navy | PTE text and navy strokes |
| Courier for code-like tokens | Addresses and section names, though rare |
| Red emphasis | `#C00000`, `#990000`, `#FF0000` |
| Green/pink contrast pair | `#D5F1CF` / `#F1C7C7` on several diagrams |
| Arial Narrow Bold page numbers in Quartz PDFs | Matches lecture 07 |

Lecture 17 restores several lecture-02 observations that lecture 07 had
weakened: Times Bold wordmark, universal header on this deck, and
`#000066` navy.

### Extended

| Addition | Evidence |
| --- | --- |
| Three-level outlines | Pages 9 and 39 |
| Calibri Bold Italic defined terms | 1256 italic-bold chars; dark-red terms |
| Gray diagram labels `#595959` | Page-table captions on pages 10–17 |
| Yellow `#F6F5BD` as a region fill | Address-space and gap diagrams |
| Nearby lavender/green/pink hexes | `#ADADEB`, `#D6D6F5`, `#DBF2DA`, `#F6D2D2` |

### Contradicted

These checks fail as course-wide statements. Local earlier observations
can still stand.

| Claim under test | Lecture 17 result | What is negated |
| --- | --- | --- |
| Page number is Calibri Bold | Arial Narrow Bold on 39/39 | Universality of the lecture-02 face |
| Wordmark face is stable across lectures | Times Bold here; Gill Sans on lecture 07 | Cross-lecture face stability |
| Title slide omits the page number | Page 1 is numbered | Universality of the lecture-07 omission |
| Agenda gray is `#A6A6A6` or `#C0C0C0` | Dominant dimmed text is `#7F7F7F` | Those hexes as the only agenda grays |
| `#000066` is the course-wide data navy | Present here and in lecture 02; absent in lecture 07 | Course-wide use, not the lecture-02/17 observation |
| `#FF0000` is a major recurring highlight | 23 chars on one page | Lecture-07 frequency as a course-wide rule |

### Context-specific

| Style | Role in this lecture |
| --- | --- |
| Dark green `#003300` | Main-memory labels |
| Lavender `#ADADEB` | Cached, valid, or mapped pages |
| Green Yes / pink No | Permission bits |
| Pink / green / lavender / yellow / gray segments | Linux virtual address space |
| Gray invalid rows; pink null PTEs | Page-table state |

### Unverified

| Item | Why evidence is insufficient |
| --- | --- |
| Hyperlink `#009999` | No link color observed |
| `#262699` diagram navy | Absent here; lecture 07 only so far |
| `#F2F2F2` as a code-panel ground | Hex recurs, but this lecture has no listing panels |
| Lecture-07 yellow/green caller-callee panels | Not tested by this VM lecture |
| Theme XML, authored fonts, Monaco substitution | PDF-only round |

## Hypothesis tests

Full records are in `data/hypotheses.json`.

### Visual Identity — partially supported

Stable across the three lectures: white 4:3 canvas, maroon header as
default chrome, white header wordmark, Calibri hierarchy, maroon
bullets, black body text, footer citation.

Not fully stable: header on every slide, wordmark face, page-number
face, title-slide numbering.

Lecture 17 and lecture 07 share the Quartz exporter and still disagree
on wordmark face and header coverage. Exporter difference alone does
not explain every chrome change.

### Shared Visual Vocabulary — supported

Green, pink, lavender, yellow, gray, navy, and red recur. Reuse does
not keep one object or one meaning. Lecture 02 uses green/pink for
mapping, lecture 07 for procedures and registers, lecture 17 for
permissions, allocation, and address-space segments.

### Contextual Encoding — supported

Lecture 17 binds colors to VM teaching objects: lavender cached pages,
green/pink permissions, gray invalid PTEs, pink null PTEs, and a
multi-color Linux address space. Those bindings are not the lecture-02
mapping grammar or the lecture-07 procedure grammar.

### Color Families — partially supported

Nearby-hex evidence is in `data/color_family_distances.json`.

Supported as nearby clusters:

- pale greens `CDF1C5` / `D5F1CF` / `CCFFCC` / `DBF2DA`
- pale pinks `F1C7C7` / `EFBFBF` / `F6D2D2`
- pale lavenders `D1D1F0` / `D6D6F4` / `D6D6F5` / `CBCCF3`
- light gray fills `F2F2F2` / `F5F5F5` / `D9D9D9`

Not established:

- `#000066` and `#262699` as one navy family; RGB distance is about 74
- `#ADADEB` as the same swatch as `#D1D1F0`; distance is about 51
- `#7F7F7F` and `#A6A6A6` as one gray-text swatch
- exact authored identity of nearby PDF hexes, especially `D6D6F4` vs
  `D6D6F5` at distance 1.0

### Universality versus rule negation — supported

A failed cross-lecture check can limit scope without erasing the
original observation.

| Local rule that still holds | Failed universal form |
| --- | --- |
| Lecture 02 and 17 use Times Bold wordmarks | Every lecture uses that face |
| Lecture 02 and 17 put the header on every page | Every lecture does so |
| Lecture 02 and 17 use `#000066` navy | Every lecture uses that hex |
| Lecture 02 uses `#F2F2F2` code panels | Every lecture uses that panel ground |
| Lecture 02 and 17 use `#FF0000` sparingly | Every lecture uses it sparingly |
| Lecture 07 uses `#FF0000` as a major highlight | That frequency is course-wide |

Validation 01 contradictions should be read mainly as universality
failures unless a later lecture also breaks the local rule.

## PDF evidence limits

- No theme, master, or layout XML.
- Painted font names may be authored or substituted. Lecture 17 and
  lecture 07 share Quartz, which helps separate exporter effects from
  lecture effects, but PPTX was not parsed.
- Helvetica appears with Wingdings bullet sizes and counts.
- Hyperlink color is not recoverable if links are absent or painted as
  ordinary text.
- Nearby fill hexes may be authored variants or exporter rounding.
- pypdf reported ignored wrong-pointing objects; extraction still
  completed for all 39 pages.
- Visual notes cover representative pages, not a pixel audit of every
  figure.

## Notes for later Consolidation

Do not apply these now.

1. Keep a Visual Identity core: white canvas, maroon default chrome,
   Calibri hierarchy, maroon bullets, footer.
2. Treat chrome faces, header coverage, and title-slide numbering as
   not fully stable.
3. Keep Shared Visual Vocabulary separate from fixed semantics.
4. Record Contextual Encoding per lecture rather than forcing one
   meaning onto green, pink, lavender, or yellow.
5. Allow Color Families only where nearby-hex and reuse evidence both
   exist. Do not merge `#000066` and `#262699` by role alone.
6. When a Validation 01 contradiction is only a universality failure,
   keep the local Extraction 01 observation and narrow the scope.
7. Leave hyperlink color, theme values, and authored chrome faces
   Unverified until PPTX or a same-condition pair is examined.

The three-lecture summary is in
[THREE_LECTURE_FINDINGS.md](THREE_LECTURE_FINDINGS.md).

## Artifacts

- `data/pdf_sources.json` — hash, metadata, page boxes
- `data/pdf_page_fonts.json`, `data/pdf_pages.json`, `data/pdf_statistics.json`
- `data/page_chrome.json` — header, wordmark, page number, fills, strokes
- `data/text_color_samples.json` — non-black text by page
- `data/independent_observations.json` — pre-comparison record
- `data/comparison.json` — classified findings
- `data/hypotheses.json` — hypothesis tests
- `data/color_family_distances.json` — nearby-hex measurements
- `data/three_lecture_findings.json` — pre-Consolidation summary
- `scripts/` — reproducible extract and compare

## Boundaries kept

- Extraction 01 and Validation 01 files were not modified.
- Consolidation was not performed.
- The website was not modified.
- No visual redesign or production implementation was produced.
- Lecture PPTX / PDF files were not copied into the repository.

This round stops for Maintainer Review.
