# Visual Redesign — Foundation Consumption

Status: exploration candidate, not a product Design System. Maintainer approval is required before any production implementation.

## Inputs and comparison

- Canonical baseline: `f5e99bcab7081013d4d6c14b694efe00346b5f93`; existing site source and Systems Atlas visual foundation (`docs/VISUAL_FOUNDATION.md`).
- Primary visual research: [Consolidation 01](../../design-language/consolidation-01/DESIGN_LANGUAGE.md), including `data/colors.json`, `data/typography.json`, `data/evidence_index.json`, and its standalone showcase. We consume the consolidated results, not the source slides or earlier extraction pipeline.
- Its sample is 158 pages from L02, L07, L17, with two exporters; spacing, motion and a website grammar were not established by the research.

The present Systems Atlas uses warm paper (#f8f5ed), beige plates, brown ink (#251e17), oxide (#9c3f29), a large Georgia display title and compact monospace metadata. Its strength is an editorial, original educational site: restrained page structure, linked lecture index, focused experiments, visible labels and explanatory notes. Its weakness for this brief is that nearly every figure borrows the same brown vocabulary, making the link to the CSAPP lecture material weak and forcing content-specific colors into decorative variants of the shell.

## Direction 01: Lecture Companion

A precise white technical workbook, not a web reconstruction of PowerPoint. Preserve the established information architecture, questions, original figures, reciprocal language editions and existing controls. Replace the publication's warm, serif-led identity with a clear maroon/white identity and humanist sans hierarchy; give the instructional diagram optical priority. Identity is sparse and consistent; color inside a model means what that particular model says.

| Layer | Inherit | Adapt or omit | Reason |
|---|---|---|---|
| Visual identity | White canvas #FFFFFF, black text #000000, exact maroon #990000 full-width bar, inverse wordmark, bold sans headings, a few maroon square markers | Site wordmark stays CSAPP Explorer, not CMU's wordmark; no slide numbers, 4:3 canvas, fixed footer or institutional branding | Recognizable relationship without institutional impersonation or scaling a slide to a website |
| Typography | Calibri role distinction and Courier role for technical data; black primary, subtle gray captions | Local Calibri/Carlito/Segoe UI/system sans fallbacks, Japanese sans; Courier New/Liberation Mono or native monospace; responsive 36–56px heading and ~16px prose instead of pt sizes | Fonts not redistributed; fallback rendering differs by OS; maintain text wrapping, readable Japanese and keyboard access |
| Shared vocabulary | #000066 and #262699 remain distinct; #F2F2F2, #CDF1C5, #F1C7C7, #EFBFBF, #F6F5BD, #D5F1CF, #D6D6F4, #ADADEB, #D9D9D9 remain usable observed swatches | Use a darker teal #006E70 for ordinary text links (adapted from L02 #009999); #595959 for secondary text, subtle neutral lines for web controls; no universal pastel color meanings | Small text contrast on white; nearby source swatches are not collapsed; lines/fills are a web choice |
| Contextual encodings | L02: navy numeric/bit readings, pink sign weight, green/pink mapping readings; L07: caller yellow, callee green, lavender stack/return data, red instruction/change emphasis | L02 set bits are navy; red sign emphasis is distinct from changed bits. L07 red #C00000 instead of #FF0000 for small active instruction text. Gray inactive words and explicit Next/Ran, Changed, %rsp remain | Do not mistake bit=1 for bit change; preserve legible technical semantics with labels and contrast |
| New local encoding | Shared light fills and navy coordinates in Memory Layout | L08 field identities are independently assigned lavender/yellow/green/pink, gray/dashed/hatched padding; not an L17 VM mapping | Prove the vocabulary scales beyond observed contexts without assigning a course-wide global code |
| Homepage schematic | Original memory hierarchy figure; navy rules/labels and #ADADEB for the highlighted cache | Local emphasis, not proof of a course-wide cache color | Shared identity and an independent teaching diagram |

## Explicit tradeoffs

1. Keep current layout, copy and figure geometry as the comparison control. A reduced hero title and tighter visual spacing are typography/visual adjustments, not a new navigation model.
2. Avoid excessive "school website" red. Maroon is concentrated in the header, primary actions and thin rules; the learning state is expressed by context-specific labels, not branding.
3. No new diagrams based on source screenshots, no lecture slide assets, no external font downloads, no new business logic. We do not claim the CSS is the observed lecture token set.
4. The maroon bar is the default website chrome, not a requirement that all future teaching figures or surfaces carry a bar. L07's figure-only exceptions remain relevant.
5. Do not promote the proposed sample CSS into a global Design System until the Maintainer accepts the direction. Foundation remains a separate research artifact.

## Validation questions

- Does the masthead/typography communicate a CSAPP relation without making the site look like a slide deck?
- Is the experiment itself the strongest visual object? Are the interface chrome and instructional color grammars distinct?
- Can one read the same values, labels, Next/Ran states, and reordered field bytes without relying on color?
- Does the local field assignment in the L08 example feel consistent with the palette, without falsely claiming L17's semantic mapping?
- Do EN and JA remain legible and navigable in both desktop and phone-width samples?
