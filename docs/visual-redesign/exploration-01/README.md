# Visual Exploration 01 — Lecture Companion

**Status:** Ready for Maintainer Review. This is an independent design exploration, not production implementation or an approved product Design System.

- [Foundation Consumption](foundation-consumption.md): observed/induced/suggested evidence, identity / vocabulary / contextual encoding separation, comparison and choices.
- [Interactive Showcase](showcase/index.html): a single HTML file. Download/open in a normal browser, no server, account, or external assets required. The review toolbar selects Home, Integer Representation (L02), Stack Frame (L07), and Memory Layout (L08); both English and Japanese; desktop and phone. Switch between the current Systems Atlas and the proposed Lecture Companion without resetting the currently running experiment. Site links open the live original separately.
- [Exploratory CSS](showcase/direction.css): deliberately separate from Foundation and `site/`.
- [Reproducible build](build_showcase.py): reuses current site HTML, styles, exact model/controller logic and the checked-in trace; only asset transport and link destination adaptation are required for the standalone file.
- [Browser verification](verify_showcase.py): optional Playwright QA, not a product dependency.

## Provenance

Baseline commit: `f5e99bcab7081013d4d6c14b694efe00346b5f93`.

- Published `site/` tree: `d129f97b3e5a7701c76a63eba88c5d3d432c2f3f`
- Consolidation 01 Foundation tree: `677d2945280e33ede13d6a17094c82d6efdd195c`
- Standalone Showcase SHA-256: `2f5feb95dead4a59bde27ee4986bba99f9be0376f7deca065828dd88031f1844`

No content under either baseline tree changes. No official slide copies, screenshots, proprietary fonts or other external assets are embedded. Actual product HTML, teaching text, native traces and models are from the existing BSD-licensed project. No production Pages deployment or workflow modification is authorized for this review.

## Verification

- Chromium 143.0.7499.0: 24 specimen/edition/viewport combinations (4 pages × EN/JA × 1440/390/320), both visual modes; no horizontal overflow, no runtime page errors.
- Real interaction checks: integer 1001 → 1010; Stack Frame forward/back; Memory Layout 24 B → 16 B; visual mode toggles preserve the existing live experiment state. Desktop phone-width mode preserves state too.
- Visual inspection of rendered home, integer, stack and memory views, including Japanese and narrow screens. Reduced the inherited oversized Japanese desktop heading after inspection.
- Existing repo regression: `python3 -m unittest discover -s tests -v`, 49 tests passed. Production CI not dispatched because this review does not publish.
- Browser QA uses a temporary Chromium executable only; no package added to the project. Physical Safari/VoiceOver and course-wide application remain unverified.

## Review gate

1. Accept or revise the white/maroon, humanist sans visual identity.
2. Accept or revise the distinct teaching color mappings in the L02/L07 and L08 comparison.
3. Confirm the degree of visual continuity versus the prior Systems Atlas publication.
4. Only after these decisions, consolidate a product Design System and apply it to the remaining website, including the Lecture Index and remaining Explorers, with full production regression.

Do not apply this exploratory stylesheet directly to production merely because these four pages pass.
