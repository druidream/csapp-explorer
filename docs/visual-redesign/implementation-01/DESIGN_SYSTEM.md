# Lecture Companion — Product Design System 01

**Status:** Maintainer approved the visual direction on 2026-12-28 (JST).
This is the product system, independent from
[Consolidation 01](../../design-language/consolidation-01/DESIGN_LANGUAGE.md).
[Exploration 01](../exploration-01/README.md) remains a historical acceptance
artifact; rebuild its standalone comparison from its pinned original baseline,
not the redesigned site.

## Identity

| Role | Product value |
| --- | --- |
| Canvas / ink | #FFFFFF / #000000 |
| Masthead, primary action | #990000, white text; #800000 hover |
| Link | #006E70 with underline (darkened source teal for text contrast) |
| Secondary text / surface / border | #595959 / #F2F2F2 / #C9CBD1 |
| Code and numeric data | #000066; #262699 remains a separate navy |
| Active instruction | #C00000, with text/border also indicating state |
| Focus | 3px #262699 outline; #FFFF99 on the maroon masthead |

Typography uses one shared Calibri, Carlito, Segoe UI, Hiragino Sans,
Yu Gothic, Noto Sans CJK JP, system sans chain for both editions. Shared
Courier New / Liberation Mono / Menlo with CJK fallback for machine data. No bundled or downloaded fonts. Responsive heading scale, line length
and rectangular diagrams replace slide point sizes and 4:3 canvas. The
full-width maroon masthead identifies the site, not CMU. Global navigation
and responsive breakpoints remain those of the existing site.

## Shared vocabulary, contextual encoding

A swatch is not a semantic enum. Use dark text on pale fills, borders,
explicit labels and shapes to retain meaning apart from color. Do not map
every green cell to success or red to failure. Local CSS owns the mapping.

| Explorer | Contextual mapping |
| --- | --- |
| Integer | Navy bit value; pink sign area; green unsigned and pink signed readings. |
| Floating Point | Pink sign, pale yellow exponent, green fraction; navy normal, dark teal subnormal, red indicated selection. |
| Stack Frame | Pale yellow caller, green callee, lavender stack, pink changed registers/words, gray inactive; labelled Next/Ran/Changed. |
| Memory Layout | Pale yellow/green/pink/lavender field identities; dashed internal and hatched tail padding. |
| Control Flow | Navy visited edges, patterned pending edges, red current edge, pale yellow current block, pink changed registers/flags. |
| Cache | Pale yellow tag, green index, lavender offset; navy hit gauge, lavender current matrix cell with red border. |

Integer and Stack Frame deliberately preserve the reviewed source-inspired
mappings. Memory Layout, Floating Point, Control Flow and Cache use product
assignments, not claims of course-wide fixed color meaning. No lecture
artwork or brand wordmark is reproduced.

## Implementation

Shared tokens, typographic roles, masthead, figures and lecture list live in
`site/style.css`. Each Explorer retains its own layout and local teaching
colors in its existing `explorer.css`. All English and Japanese documents
use these same CSS files; no markup, copy, JS, model, native trace, link, data
or routing changes. The existing legacy Cache redirect remains. Production
deploys the existing static `site/` directory only, not the research or
Showcase. No backend, dependency or host changes.

## Verification and rollback

Run the 36-test product suite and the optional browser check in this folder.
The 14 earlier research tests are preserved in the separate evidence archive
workflow (see [Research Archive](../../design-language/RESEARCH_ARCHIVE.md)).
Serve `site/` at the existing project prefix or pass the public Pages URL:

```sh
python3 -m unittest discover -s tests -v
python3 docs/visual-redesign/implementation-01/verify_site.py --base https://druidream.github.io/csapp-explorer/
```

Browser QA requires separately installed Playwright/Chromium; it is not a
production dependency. Test all eight current pages (six Explorers, home and
lecture index), both editions, and desktop and narrow widths. The existing
release relay runs the native/unit/site/localization checks against the exact
tree before promoting main, then dispatches the Pages workflow for that SHA.
Rollback would be a separately authorized ordinary revert of the release,
never a force push; the existing baseline remains in Git history.

Local verification before evidence isolation: 49 existing tests passed and Chromium 143.0.7499.0
passed 48 page/edition/viewport combinations (1440, 390, 320 px), real
controls in all six Explorers, lecture search, keyboard focus, no horizontal
overflow or page errors, and both legacy Cache redirects. Rendered desktop
and phone states inspected. Physical Safari and VoiceOver are not verified.

After isolation, the 36-test product suite (including the new boundary
check), 14 research tests against restored evidence, and 19 relay tests
were run independently. The published product CSS is byte-identical to the
48-combination browser-verified revision.

## Language-neutral layout

Locale selects text and accessible labels only. Use the same component
geometry, font fallback chain, typography scale, breakpoints, and diagram
coordinates in every edition. Natural text wrapping is allowed; avoid
locale-specific CSS selectors and localized SVG layout variants. See the
[Language Parity 01 audit](../language-parity-01/REPORT.md) and the
product layout regression tests.

### Fixed wordmark

The untranslated product identity is one shared
`site/assets/wordmark.svg` vector artwork. The brand is not a locally
shaped text run, so content language or fallback font selection cannot
change its dimensions or glyphs. Maintain its shared size tokens and
localized accessible anchor label. See the
[Wordmark Parity 02 report](../wordmark-parity-02/REPORT.md).
