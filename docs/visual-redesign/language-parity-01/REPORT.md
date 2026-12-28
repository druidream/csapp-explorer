# Language-neutral layout review 01

Baseline: `cf3132264f17845ba1acaad0ffc7cd871b91cb3b`, Lecture Companion.
Scope: all eight live page types (home, lecture index, six Explorers),
English and Japanese, desktop 1440 and narrow 390/320 CSS pixels;
legacy Cache redirects are included in the separate interaction regression.

## Findings

Static audit found **16 CSS rule blocks with explicit language selectors**,
all in `site/style.css`. Some were superseded or repeated the same rule.
The Chromium audit grouped their actual effects into **10 distinct CSS
design differences**, plus **one independent localized SVG geometry
difference**, for **11 distinct cases** rather than counting every repeated
instance across pages. Three global cases affected all eight page types.

| # | Effective difference | Affected pages | Baseline example |
| --- | --- | --- | --- |
| 1 | Global sans/mono font stack | all eight | Wordmark nominally 20.32px in both, but rendered 148.06px wide EN vs 173.48px JA at 1440px. |
| 2 | Text case transform | all eight | uppercase vs none on label styles. |
| 3 | Heading tracking and line-height | all eight | Home H2 at 1440: 37.76px vs 38.08px line height; -0.64px vs -0.8px tracking. |
| 4 | Home hero H1 scale | home | 60.8px vs 54.4px at 1440px. |
| 5 | Diagram font role | home, control flow | Separate JA sans override replaced shared diagram font families, even on numeric/small labels. |
| 6 | Small SVG label scale | home | 12px vs 13px. |
| 7 | Control flow block label scale | control flow | 17px vs 16px desktop (20px vs 16px narrow). |
| 8 | Control flow edge label scale | control flow | 16px vs 14px narrow. |
| 9 | Table heading wrap | memory layout | overflow-wrap normal vs anywhere. |
| 10 | Step marker wrap | stack frame | white-space normal vs nowrap. |
| 11 | Main memory SVG label | home | two EN text nodes at y=119/141 vs one JA node at y=132. |

The common navigation had intrinsic width variation (210.61 vs 199.48px at
1440px), not an additional language-specific CSS selector. Stabilized its
three slots and language switch while retaining active-link semantics.

## Product rule and fix

One shared font fallback chain, size, typographic hierarchy, spacing,
wrapping policy, responsive breakpoints and visual geometry apply regardless
of language. Prefer natural glyph fallback over changing the font chain at
root language boundaries. Same layout template and SVG labels retain their
coordinates and roles. Localized strings may wrap naturally; fixed heights
must not clip longer translations. Equal design properties do not imply
every translated paragraph occupies the same number of lines.

Removed all language-conditioned CSS rules. Use common CJK-capable font
stacks, one H1 scale and tracking/line-height, shared technical diagram
labels, common memory-table overflow and stack-label nowrap. Home main
memory uses one centered label in both editions. The global nav uses
identical sizes for both primary destinations and the language toggle.
No teaching logic, native data, interactive model or IA is changed.

## Reproduction and regression

`verify_language_layout.py` measures computed CSS in 48 combinations.
It toggles only the document language on an already-rendered DOM without
replacing text, comparing 28 style properties across its elements. This
separates design rules from intrinsic translation length. Actual EN/JA pages
are separately compared for header typography, SVG text geometry, nav slot
sizes and horizontal overflow. Use `--audit` against the baseline to report
differences. No runtime dependency is added.

Chromium 143: baseline 11 distinct cases; repaired 48/48 combinations,
zero language-conditioned differences, no horizontal overflow/errors.
Example: home H1 60.8px in both at 1440; wordmark width 148.06px in both;
navigation width 283.19px in both. Unit tests prevent reintroducing
language selectors or locale-specific SVG geometry/inline design styles.
Natural text reflow is expected. Physical Safari/VoiceOver not verified.

The [baseline measurements](baseline-observations.json) and
[fixed measurements](fixed-observations.json) preserve the actual computed
style results. The full product regression passed all 38 tests (36 existing
plus 2 new). The existing browser interaction check passed all 48
combinations, including all six model interactions, lecture search, keyboard
focus, both legacy redirects and mobile layouts.
