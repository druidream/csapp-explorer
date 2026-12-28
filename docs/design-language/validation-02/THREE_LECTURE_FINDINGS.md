# Three-lecture findings for later Consolidation

This is a pre-Consolidation evidence summary across:

- Lecture 02, Bits, Bytes, and Integers — Extraction 01
- Lecture 07, Machine-Level Procedures — Validation 01
- Lecture 17, Virtual Memory Concepts — Validation 02

It does not replace those records. It does not create a consolidated
Design Language.

## Stable candidates

These recur in all three lectures:

- 720 × 540 pt white canvas
- maroon `#990000` header as default chrome
- white header wordmark
- Calibri title / level-1 / level-2 / footer hierarchy
- maroon bullets
- black primary text
- dimmed inactive agenda items, with maroon bullets retained
- a red emphasis family
- green, pink, lavender, yellow, and gray fills as reusable diagram
  vocabulary

## Not fully stable

- Header on every page: lecture 07 omits it on 7 figure pages
- Wordmark face: Times Bold on lectures 02 and 17; Gill Sans on most
  lecture 07 header pages
- Page-number face: Calibri Bold in lecture 02 PDF; Arial Narrow Bold in
  the two Quartz PDFs
- Title-slide page number: absent on lecture 07 page 1; present on
  lecture 17 page 1
- Navy hex: `#000066` on lectures 02 and 17; absent on lecture 07, which
  uses `#262699` for some diagram labels
- Agenda gray hex: lecture 02 uses `#A6A6A6` / `#C0C0C0` more; lectures
  07 and 17 use `#7F7F7F`
- Code-panel ground: gray on lecture 02; yellow/green on lecture 07;
  lecture 17 has almost no listings
- `#FF0000` frequency: sparse on lectures 02 and 17; major highlight on
  lecture 07

## Shared vocabulary, changing encoding

The same color families attach to different teaching objects:

| Family | Lecture 02 | Lecture 07 | Lecture 17 |
| --- | --- | --- | --- |
| Green | Positive mapping cells | Callee panels; callee-saved registers | MMU, Yes permissions, allocated pages |
| Pink | Negative mapping or sign cells | Return registers, `%rsp`, some frames | CPU/PTBR, No permissions, null PTEs |
| Lavender | Process boxes / cells | Stack regions, argument registers | Cached, valid, or mapped pages |
| Yellow | Highlighted memory or table cells | Caller / C panels; live frames | Read-only segment; unallocated gaps |
| Gray | Code panels; some tables | Inactive call-chain; optional stack regions | Unused cells; invalid PTE rows |
| Navy | Hex tables, listings, addresses | Mostly absent; `#262699` diagram labels | Page-table values and rules |

Reuse is evidence of vocabulary. It is not evidence of one fixed
semantic role.

## Color-family status

Nearby pale fills support provisional families for green, pink,
lavender, yellow, and light gray. Two cautions remain:

- `#ADADEB`, the lecture 17 lavender workhorse, is farther from
  `#D1D1F0` than the pale lavenders are from each other.
- `#000066` and `#262699` share a navy neighborhood of use, but they are
  not nearby hexes.

Exact authored identity of nearby PDF hexes remains limited by exporter
differences. Lectures 07 and 17 share Quartz and still disagree on some
chrome, so exporter is not a complete explanation.

## How to read earlier contradictions

Validation 01 contradicted several Extraction 01 statements as
course-wide rules. Lecture 17 restores some of those local rules:

- Times Bold wordmark
- header on every page of this deck
- `#000066` navy

Those restorations support a narrower reading: the lecture 02
observation can stand, while the course-wide form does not.

Other Validation 01 contradictions remain limited by lecture 17:

- page numbers are still not Calibri Bold
- agenda gray is still not mainly `#A6A6A6`
- `#FF0000` is still not a major highlight here

## Still unverified

- hyperlink `#009999` outside lecture 02
- theme-declared values for lectures 07 and 17
- authored versus painted chrome faces
- Monaco substitution outside lecture 02

## Consolidation boundary

This file is input for a later Consolidation round. No consolidated
palette, type scale, or production token set is issued here.
