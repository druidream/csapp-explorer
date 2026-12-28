# Fixed wordmark and locale visual parity 02

Baseline: `b21233d6b35ed834e18fdfa59c0dd85ebe184a25`.
Owner clarified that Header means the red masthead and specifically the
unchanged English product name, not the page H1.

## Failure and correction

The first parity audit verified computed declarations. This was insufficient
to prove the same glyphs actually rendered. The product-name text inherited
the document's language. The CSS font stack included generic and CJK fonts.
According to [CSS Fonts 4](https://www.w3.org/TR/css-fonts-4/), a browser's
actual generic font substitution may depend on the content language and
platform preferences without changing the computed font declaration.
GitHub Pages also served the stylesheet with `Cache-Control: max-age=600`,
making stale pre-fix CSS another plausible contributor.

The exact failing OS/browser font choice on the owner's device was not
observed. On the baseline, Linux Chromium selected Carlito Bold and
Liberation Mono Bold in both editions; the Linux WebKit WPE comparison also
rendered equal wordmark rectangles and pixel images. Do not claim we
reproduced the owner's Mac-specific mismatch.

**Fix the invariant, not one browser's fallback:** the fixed brand is now a
single shared path-only SVG image, not text shaped separately in each page's
language context. Its dimensions reproduce the already-approved reference
specimen: 148.0625 by 24.375 CSS px at desktop, scaled with the same common
mobile size. The anchor still has its localized accessible name and the
image has its fixed English alt text. No font downloads, webfont timing,
contextual glyph choice, or per-edition SVG geometry are involved. All
sixteen pages use the same asset. The shared stylesheet is revisioned to
`style.css?v=wordmark-02` to prevent a stale stylesheet from mismatching the
new markup.

## Whole-site follow-up

- Inspected all eight product CSS files: no language-conditioned selectors.
- Inspected all fifteen product JavaScript files, including all
  locale-dependent text rendering, state classes, SVG coordinates/colors,
  and inline graphic styles. Only `site/i18n.js` reads the document language.
  The locale boolean is now private to the text translator; no controller
  can import it to branch on layout, style, or state. The 178 existing
  translation calls are presentation strings, accessibility labels or
  formatted text; visual state/geometry follows the unchanged shared model.
- No locale-specific graphics or alternate stylesheet resources are used.
  Both editions retain natural language glyph fallback for translated text
  and natural reflow; that is not a separate product layout or color scheme.
  The invariant Latin brand has no platform font fallback.

## Verification

[Chromium 143](chromium-observations.json) and
[Linux WebKit WPE 26.5](webkit-observations.json) each passed 48 page/edition/
viewport combinations and 36 interacted-state checks, including all six
Explorers. The tests compare:

- real rasterized wordmark pixels and fixed masthead/nav rectangles in
  English and Japanese browser contexts; all 48 paired comparisons
  across engines are identical within each engine;
- 41 computed font, layout, color, fill, stroke and related properties
  of the same DOM under a language toggle, and of corresponding actual
  localized roles, before and after representative model changes;
- no horizontal overflow, runtime errors, or different brand asset URL.

The 40-test product suite passes. Two new tests enforce the shared
path-only artwork and private text-translation input. The earlier tests
continue to enforce no language selectors and identical static graphic
geometry. Native Safari on the owner's Mac is still not independently
verified; the asset removes the wordmark's font-selection mechanism rather
than depending on identical platform rendering.

## Artwork provenance

The original product mark is vector artwork composed from the same
Carlito Bold (product name) and Liberation Mono Bold (angle bracket icon)
that were actually selected on the reference browser. No fonts are shipped.
Both typefaces are licensed under the SIL Open Font License 1.1:
[Carlito project](https://github.com/googlefonts/carlito) (Copyright 2013
The Carlito Project Authors) and
[Liberation Fonts](https://github.com/liberationfonts) (Copyright 2010
Google Corporation and 2012 Red Hat, Inc.).
The [generator](generate_wordmark.py) is separately reproducible using
FontTools and Pillow and these pinned local font inputs:

- Carlito Bold SHA-256: `51edbfa32d8af939913ae1f4ad0a5173e32083499218c133384638090295f0b0`
- Liberation Mono Bold SHA-256: `ddce09ee3483b2d5faf61f0baba8592e76e0ac6dd4ab36683e5334c288bf5eef`

Generated `site/assets/wordmark.svg` SHA-256:
`10b4d5077fcd83c44c3f18a96b9a77e0e8090ebce3cc1f8c09a52541e3939b26`.
This is only static product identity artwork, not CMU artwork or a
redistributed font.
