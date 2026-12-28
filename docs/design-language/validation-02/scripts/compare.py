#!/usr/bin/env python3
"""Compare independent lecture-17 observations with earlier research."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_dump(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def dict_from_pairs(pairs):
    return {key: value for key, value in pairs}


def rgb(hex_color: str) -> tuple[int, int, int]:
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def dist(a: str, b: str) -> float:
    return sum((x - y) ** 2 for x, y in zip(rgb(a), rgb(b))) ** 0.5


def classify() -> list[dict]:
    return [
        {
            "id": "canvas-4x3",
            "claim": "Lecture slides use a 4:3 canvas of 720×540 pt.",
            "verdict": "Confirmed",
            "lecture_17": "39/39 pages are 720×540 pt.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "white-ground",
            "claim": "The ground is white.",
            "verdict": "Confirmed",
            "lecture_17": "White fills dominate; rasters show a white slide field.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "header-maroon",
            "claim": "A full-width maroon header bar uses #990000.",
            "verdict": "Confirmed",
            "lecture_17": "Header bar #990000 is present on 39/39 pages.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "header-universal",
            "claim": "The maroon header appears on every slide.",
            "verdict": "Confirmed",
            "lecture_17": "39/39 pages have the header bar and wordmark.",
            "against": ["extraction-01"],
            "note": "This confirms the lecture-02 observation on this deck. Validation 01 already showed the universal form is not course-wide.",
            "universality": "lecture-local confirmation; course-wide universality remains contradicted by lecture 07",
        },
        {
            "id": "header-default-chrome",
            "claim": "The maroon header is default lecture chrome.",
            "verdict": "Confirmed",
            "lecture_17": "Present on every lecture-17 page, including the title slide.",
            "against": ["validation-01"],
        },
        {
            "id": "wordmark-times-bold",
            "claim": "The header wordmark is Times New Roman Bold 12 pt white.",
            "verdict": "Confirmed",
            "lecture_17": "TimesNewRomanPS-BoldMT 12 pt white on 39/39 pages, 624 chars.",
            "against": ["extraction-01"],
            "note": "Lecture 17 uses the same Quartz exporter as lecture 07, where Gill Sans appeared. That weakens an exporter-only explanation for the lecture-07 wordmark.",
        },
        {
            "id": "wordmark-single-face",
            "claim": "The wordmark face is stable across lectures.",
            "verdict": "Contradicted",
            "lecture_17": "Lecture 17 matches lecture 02 Times Bold. Lecture 07 used Gill Sans on most header pages.",
            "against": ["validation-01"],
            "universality": "negates cross-lecture face stability, not the lecture-02 or lecture-17 Times Bold observation",
        },
        {
            "id": "footer-calibri-10",
            "claim": "The footer is Calibri about 10 pt black.",
            "verdict": "Confirmed",
            "lecture_17": "Calibri 10 pt black is a top combo (3159 chars).",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "page-number-calibri-bold",
            "claim": "The page number is Calibri Bold about 10 pt black.",
            "verdict": "Contradicted",
            "lecture_17": "Pages 1–39 use ArialNarrow-Bold 10 pt black.",
            "against": ["extraction-01"],
            "universality": "negates Calibri Bold as the only page-number face; lecture 02 observation can still stand",
        },
        {
            "id": "page-number-arial-narrow",
            "claim": "Quartz lecture PDFs paint page numbers as Arial Narrow Bold.",
            "verdict": "Confirmed",
            "lecture_17": "ArialNarrow-Bold 10 pt on 39/39 pages. Lecture 07, also Quartz, used the same face.",
            "against": ["validation-01"],
            "note": "Same-exporter agreement. Whether the authored face is Arial Narrow remains Unverified without PPTX.",
        },
        {
            "id": "title-slide-page-number",
            "claim": "The title slide omits the page number.",
            "verdict": "Contradicted",
            "lecture_17": "Page 1 shows page number 1 in Arial Narrow Bold.",
            "against": ["validation-01"],
            "universality": "lecture 07 omitted the title-slide number; lecture 17 does not",
        },
        {
            "id": "title-calibri-bold-36",
            "claim": "Slide titles are Calibri Bold 36 pt black.",
            "verdict": "Confirmed",
            "lecture_17": "Calibri-Bold 36 pt black is a top combo (892 chars).",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "level1-calibri-bold-24",
            "claim": "Level-1 text is Calibri Bold 24 pt black.",
            "verdict": "Confirmed",
            "lecture_17": "Calibri-Bold 24 pt black is a top combo (1896 chars).",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "level2-calibri-20",
            "claim": "Level-2 body text is Calibri 20 pt black.",
            "verdict": "Confirmed",
            "lecture_17": "Calibri 20 pt black is the largest combo (3696 chars).",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "calibri-hierarchy",
            "claim": "The Calibri title / L1 / L2 / footer hierarchy holds.",
            "verdict": "Confirmed",
            "lecture_17": "36 / 24 / 20 / 10 pt Calibri roles recur as top combinations.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "maroon-bullets",
            "claim": "Bullets are maroon #990000, often Wingdings.",
            "verdict": "Confirmed",
            "lecture_17": "Wingdings2 14.4 pt and Wingdings 22 pt appear in #990000, with Helvetica at the same sizes and counts.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "three-level-outline",
            "claim": "Outlines use three bullet levels.",
            "verdict": "Extended",
            "lecture_17": "Pages 9 and 39 show level-1, level-2, and smaller level-3 bullets.",
            "against": ["extraction-01"],
        },
        {
            "id": "dimmed-agenda-role",
            "claim": "Inactive agenda items are dimmed gray while bullets stay maroon.",
            "verdict": "Confirmed",
            "lecture_17": "Page 2 raster and Calibri-Bold 24 pt #7F7F7F on agenda pages.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "agenda-gray-7f7f7f",
            "claim": "Dimmed agenda text uses #7F7F7F.",
            "verdict": "Confirmed",
            "lecture_17": "#7F7F7F is the second non-black text color (962 chars), including agenda pages 2, 19, and others.",
            "against": ["validation-01"],
        },
        {
            "id": "agenda-gray-a6a6a6",
            "claim": "Dimmed agenda text uses #A6A6A6 or #C0C0C0.",
            "verdict": "Contradicted",
            "lecture_17": "#A6A6A6 is absent from text colors. Dominant dimmed text is #7F7F7F; diagram labels also use #595959.",
            "against": ["extraction-01"],
            "universality": "negates those hexes as the only agenda grays; lecture 02 can still have used them",
        },
        {
            "id": "data-navy-000066",
            "claim": "Navy #000066 marks data, listings, addresses, or diagram rules.",
            "verdict": "Confirmed",
            "lecture_17": "#000066 text (449 chars) labels PTE values on pages 10–17. Navy strokes are frequent: 400 rect strokes, 59 lines, 162 curves.",
            "against": ["extraction-01"],
            "note": "Lecture 17 restores the lecture-02 navy hex. Validation 01 found it absent from lecture 07.",
        },
        {
            "id": "data-navy-coursewide",
            "claim": "#000066 is the course-wide data navy.",
            "verdict": "Contradicted",
            "lecture_17": "Present here and in lecture 02, absent in lecture 07, which used #262699 for diagram labels.",
            "against": ["validation-01"],
            "universality": "negates course-wide use, not the lecture-02 or lecture-17 navy observation",
        },
        {
            "id": "diagram-navy-262699",
            "claim": "Diagram labels use navy #262699.",
            "verdict": "Unverified",
            "lecture_17": "#262699 is absent. This lecture uses #000066 instead.",
            "against": ["validation-01"],
        },
        {
            "id": "hyperlink-009999",
            "claim": "Hyperlinks use #009999.",
            "verdict": "Unverified",
            "lecture_17": "#009999 is absent. No hyperlink text was observed.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "courier-code",
            "claim": "Hex, C, and assembly use Courier New, often Bold.",
            "verdict": "Confirmed",
            "lecture_17": "Courier appears, but only 74 chars, for addresses and section names such as 0x400000, .text, and .data.",
            "against": ["extraction-01", "validation-01"],
            "note": "The face role holds where code-like tokens appear. This lecture is diagram-heavy, so Courier is rare.",
        },
        {
            "id": "code-panel-gray",
            "claim": "Code / listing panels use light gray #F2F2F2.",
            "verdict": "Unverified",
            "lecture_17": "#F2F2F2 appears 44 times on pages 3, 4, 11–16, 28, 29, as unused or unallocated cells and a chip panel, not as code listings.",
            "against": ["extraction-01"],
            "note": "The gray hex recurs. The lecture-02 code-panel role is not tested by this diagram lecture.",
        },
        {
            "id": "yellow-green-code-panels",
            "claim": "Procedure listings use yellow caller panels and green callee panels.",
            "verdict": "Unverified",
            "lecture_17": "This lecture has almost no C/assembly listings. Yellow and green fills mark VM regions and permissions instead.",
            "against": ["validation-01"],
        },
        {
            "id": "red-emphasis",
            "claim": "Red marks emphasis, defined terms, or highlighted content.",
            "verdict": "Confirmed",
            "lecture_17": "#C00000 italic marks defined terms and key numbers. #990000 marks some terms and callouts. #FF0000 marks a key-point line on page 16.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "ff0000-major-highlight",
            "claim": "#FF0000 is a major recurring highlight color.",
            "verdict": "Contradicted",
            "lecture_17": "#FF0000 appears only 23 chars on page 16. Darker reds carry most emphasis.",
            "against": ["validation-01"],
            "universality": "negates lecture-07 frequency as course-wide; lecture 07 use of #FF0000 still stands",
        },
        {
            "id": "italic-defined-terms",
            "claim": "Defined terms are often Calibri Bold Italic in a dark red.",
            "verdict": "Extended",
            "lecture_17": "Calibri-BoldItalic is frequent (1256 chars). Dark-red italic marks virtual memory, page table, working set, TLB, and similar terms.",
            "against": ["extraction-01"],
        },
        {
            "id": "diagram-gray-labels",
            "claim": "Diagram captions and secondary labels use gray text.",
            "verdict": "Extended",
            "lecture_17": "#595959 labels page-table captions and italic diagram titles. #7F7F7F also labels some diagram regions.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "dark-green-memory-labels",
            "claim": "Main-memory diagram labels use dark green #003300.",
            "verdict": "Context-specific",
            "lecture_17": "#003300 appears on pages 3, 4, 20, 21, 36 for memory labels and ellipsis marks.",
            "against": [],
        },
        {
            "id": "lavender-cached-pages",
            "claim": "Lavender fills mark cached, valid, or mapped pages.",
            "verdict": "Context-specific",
            "lecture_17": "#ADADEB is the dominant non-white fill (202), used for cached pages, valid PTEs, and mapped physical pages.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "permission-yes-no",
            "claim": "Permission tables encode Yes as green and No as pink.",
            "verdict": "Context-specific",
            "lecture_17": "Page 24 uses #D5F1CF Yes cells and #F1C7C7 No cells.",
            "against": [],
        },
        {
            "id": "address-space-segments",
            "claim": "Linux address-space segments use pink, green, lavender, yellow, and gray fills.",
            "verdict": "Context-specific",
            "lecture_17": "Page 22 assigns kernel pink, stack/heap/libraries green, data lavender, text yellow, unused/gaps gray.",
            "against": [],
        },
        {
            "id": "null-invalid-gray-pink",
            "claim": "Invalid or null table entries use gray or pink fills.",
            "verdict": "Context-specific",
            "lecture_17": "Invalid PTE rows are gray on pages 10–17. Null PTEs are pink on page 37.",
            "against": [],
        },
        {
            "id": "mapping-green-pink",
            "claim": "Green and pink fills recur as a contrast pair.",
            "verdict": "Confirmed",
            "lecture_17": "#D5F1CF and #F1C7C7 recur on addressing, permission, translation, and hierarchy diagrams.",
            "against": ["extraction-01", "validation-01"],
            "note": "The pair recurs. The bound meaning changes with the lecture.",
        },
        {
            "id": "yellow-highlight-cells",
            "claim": "Yellow fills highlight cells or regions.",
            "verdict": "Extended",
            "lecture_17": "#FFFF99 is absent. Nearby #F6F5BD marks the read-only segment and unallocated gaps.",
            "against": ["extraction-01", "validation-01"],
        },
        {
            "id": "theme-declared-values",
            "claim": "Theme accents, masters, and authored fonts can be read from the source.",
            "verdict": "Unverified",
            "lecture_17": "This validation uses the PDF only.",
            "against": ["validation-01"],
        },
        {
            "id": "near-hex-palette",
            "claim": "Nearby fill hexes form reusable families.",
            "verdict": "Extended",
            "lecture_17": "Lecture 17 adds #ADADEB, #D6D6F5, #DEDFF5, #DBF2DA, #F6D2D2 beside earlier lavender, green, and pink hexes.",
            "against": ["validation-01"],
        },
    ]


def family_evidence() -> dict:
    pairs = [
        ("D6D6F4", "D6D6F5", "lavender"),
        ("D1D1F0", "D6D6F4", "lavender"),
        ("D1D1F0", "D6D6F5", "lavender"),
        ("ADADEB", "D1D1F0", "lavender"),
        ("ADADEB", "A3A3E0", "lavender"),
        ("CDF1C5", "D5F1CF", "green"),
        ("D5F1CF", "DBF2DA", "green"),
        ("CDF1C5", "CCFFCC", "green"),
        ("F1C7C7", "EFBFBF", "pink"),
        ("F1C7C7", "F6D2D2", "pink"),
        ("FFFF99", "F6F5BD", "yellow"),
        ("F6F5BD", "FFFEB2", "yellow"),
        ("F2F2F2", "F5F5F5", "gray-fill"),
        ("D9D9D9", "D8D8D8", "gray-fill"),
        ("000066", "262699", "navy"),
        ("7F7F7F", "A6A6A6", "gray-text"),
        ("A6A6A6", "A5A5A5", "gray-text"),
        ("990000", "980002", "red"),
        ("C00000", "CC0000", "red"),
    ]
    rows = []
    for a, b, family in pairs:
        distance = round(dist(a, b), 1)
        rows.append(
            {
                "a": a,
                "b": b,
                "family_candidate": family,
                "rgb_distance": distance,
                "nearby": distance <= 40,
            }
        )
    return {
        "metric": "euclidean_rgb",
        "nearby_threshold": 40,
        "pairs": rows,
        "notes": [
            "D6D6F4 and D6D6F5 differ by distance 1.0 and may be exporter rounding of one authored fill.",
            "ADADEB is the lecture-17 lavender workhorse and is farther from D1D1F0 than the pale lecture-02/07 lavenders are from each other.",
            "000066 and 262699 share a navy role neighborhood but RGB distance is about 74, so a single navy family is not established by proximity.",
            "7F7F7F and A6A6A6 are both dimming grays but are not nearby.",
        ],
    }


def hypotheses() -> list[dict]:
    return [
        {
            "id": "visual-identity",
            "hypothesis": "A cross-lecture Visual Identity remains stable.",
            "result": "Partially supported",
            "supported": [
                "4:3 white canvas",
                "maroon #990000 header as default chrome",
                "white wordmark in the header",
                "Calibri 36 / 24 / 20 / 10 hierarchy",
                "maroon bullets",
                "black body text",
                "footer citation line",
            ],
            "not_stable": [
                "header on every slide",
                "wordmark face",
                "page-number face",
                "title-slide page number",
            ],
            "note": "Identity holds as a recurring chrome-and-type system. Several chrome details are lecture- or exporter-specific.",
        },
        {
            "id": "shared-visual-vocabulary",
            "hypothesis": "Lectures reuse a Shared Visual Vocabulary whose items need not keep one fixed meaning.",
            "result": "Supported",
            "evidence": [
                "Green and pink fills recur in all three lectures with different objects.",
                "Lavender fills recur as diagram regions with different objects.",
                "Yellow fills recur as highlight or region colors with different objects.",
                "Gray fills recur for panels, unused cells, or inactive states.",
                "Navy and red recur as diagram or emphasis colors, with lecture-specific hex and frequency.",
            ],
            "note": "Reuse of a color is not evidence of a fixed semantic role.",
        },
        {
            "id": "contextual-encoding",
            "hypothesis": "Some color use is Contextual Encoding that changes with teaching content.",
            "result": "Supported",
            "evidence": [
                "Lecture 02: yellow/green/pink for memory cells and integer mapping.",
                "Lecture 07: yellow/green for caller/callee; register colors for ABI roles; stack-frame colors.",
                "Lecture 17: lavender for cached/mapped pages; green/pink for Yes/No; gray/pink for invalid or null PTEs; segment colors in the Linux address space.",
            ],
        },
        {
            "id": "color-families",
            "hypothesis": "Nearby observed hexes can be grouped as Color Families.",
            "result": "Partially supported",
            "supported": [
                "Pale green fills CDF1C5 / D5F1CF / CCFFCC / DBF2DA are nearby.",
                "Pale pink fills F1C7C7 / EFBFBF / F6D2D2 are nearby.",
                "Pale yellow fills FFFF99 / F6F5BD / FFFEB2 are related, with FFFF99 farther from F6F5BD.",
                "Pale lavender fills D1D1F0 / D6D6F4 / D6D6F5 / CBCCF3 are nearby.",
                "Light gray fills F2F2F2 / F5F5F5 / D9D9D9 / D8D8D8 form a light-to-mid gray range.",
            ],
            "not_established": [
                "000066 and 262699 as one navy family by proximity.",
                "ADADEB as the same swatch as D1D1F0.",
                "7F7F7F and A6A6A6 as one gray-text swatch.",
                "Exact authored identity of nearby PDF hexes across exporters.",
            ],
        },
        {
            "id": "universality-versus-rule",
            "hypothesis": "A failed cross-lecture check can negate universality without negating the original lecture observation.",
            "result": "Supported",
            "examples": [
                {
                    "rule": "Maroon header chrome",
                    "still_holds_locally": "Lecture 02 65/65 and lecture 17 39/39.",
                    "universality_fails": "Lecture 07 omits the header on 7 figure pages.",
                },
                {
                    "rule": "Times New Roman Bold wordmark",
                    "still_holds_locally": "Lecture 02 and lecture 17.",
                    "universality_fails": "Lecture 07 paints Gill Sans on most header pages.",
                },
                {
                    "rule": "#000066 data/diagram navy",
                    "still_holds_locally": "Lecture 02 listings and lecture 17 page tables.",
                    "universality_fails": "Lecture 07 has no #000066 and uses #262699 for some diagram labels.",
                },
                {
                    "rule": "#F2F2F2 code panels",
                    "still_holds_locally": "Lecture 02 listing panels.",
                    "universality_fails": "Lecture 07 uses yellow/green listing panels. Lecture 17 uses #F2F2F2 for unused cells, not code.",
                },
                {
                    "rule": "#FF0000 as infrequent mark",
                    "still_holds_locally": "Lecture 02 and lecture 17 use it sparingly.",
                    "universality_fails": "Lecture 07 uses #FF0000 as a major instruction highlight.",
                },
            ],
        },
    ]


def three_lecture_findings() -> dict:
    return {
        "status": "pre-consolidation evidence summary",
        "lectures": {
            "02": "Bits, Bytes, and Integers; Extraction 01; Acrobat PDFMaker 2025",
            "07": "Machine-Level Procedures; Validation 01; Quartz 2015",
            "17": "Virtual Memory Concepts; Validation 02; Quartz 2015",
        },
        "stable_candidates": [
            "720×540 white canvas",
            "maroon #990000 header and bullets as default identity",
            "Calibri title/body/footer hierarchy",
            "dimmed inactive agenda items with maroon bullets retained",
            "red emphasis family",
            "green/pink/lavender/yellow/gray diagram fills as reusable vocabulary",
        ],
        "unstable_or_local": [
            "header on every page",
            "wordmark face",
            "page-number face",
            "exact navy hex",
            "exact agenda gray hex",
            "code-panel ground",
            "#FF0000 frequency",
            "lecture-specific encoding of green, pink, lavender, and yellow",
        ],
        "same_exporter_note": "Lectures 07 and 17 share Quartz 2015 export. They agree on Arial Narrow Bold page numbers and disagree on wordmark face and header coverage. Exporter alone does not explain every chrome difference.",
        "consolidation_not_performed": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--observations", required=True)
    parser.add_argument("--extraction-stats", required=True)
    parser.add_argument("--validation-01-stats", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()

    observations = load(Path(args.observations))
    extraction_stats = load(Path(args.extraction_stats))
    validation_01_stats = load(Path(args.validation_01_stats))
    findings = classify()
    by_verdict: dict[str, list[str]] = {}
    for item in findings:
        by_verdict.setdefault(item["verdict"], []).append(item["id"])

    lecture_17_colors = dict_from_pairs(observations["text_colors_by_chars"])
    lecture_02_colors = dict_from_pairs(extraction_stats["text_colors_by_chars"])
    lecture_07_colors = dict_from_pairs(validation_01_stats["text_colors_by_chars"])
    comparison = {
        "method": "compare_after_independent_extract",
        "lecture_17_source": observations["source"]["pdf"],
        "lecture_17_page_count": observations["source"]["page_count"],
        "shared_text_colors_all_three": sorted(
            set(lecture_17_colors) & set(lecture_02_colors) & set(lecture_07_colors)
        ),
        "lecture_17_and_02_only": sorted(
            (set(lecture_17_colors) & set(lecture_02_colors)) - set(lecture_07_colors)
        ),
        "lecture_17_and_07_only": sorted(
            (set(lecture_17_colors) & set(lecture_07_colors)) - set(lecture_02_colors)
        ),
        "lecture_17_only_text_colors": sorted(
            set(lecture_17_colors) - set(lecture_02_colors) - set(lecture_07_colors)
        ),
        "findings": findings,
        "counts_by_verdict": {key: len(value) for key, value in by_verdict.items()},
        "ids_by_verdict": by_verdict,
    }
    out = Path(args.out_dir)
    json_dump(out / "comparison.json", comparison)
    json_dump(out / "color_family_distances.json", family_evidence())
    json_dump(out / "hypotheses.json", {"hypotheses": hypotheses()})
    json_dump(out / "three_lecture_findings.json", three_lecture_findings())
    print(
        "findings="
        + str(len(findings))
        + " "
        + " ".join(f"{k}={v}" for k, v in comparison["counts_by_verdict"].items())
    )


if __name__ == "__main__":
    main()
