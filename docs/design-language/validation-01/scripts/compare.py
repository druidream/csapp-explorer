#!/usr/bin/env python3
"""Compare independent lecture-07 observations with Extraction 01."""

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


def classify() -> list[dict]:
    return [
        {
            "id": "canvas-4x3",
            "claim": "Lecture slides use a 4:3 canvas of 720×540 pt.",
            "verdict": "Confirmed",
            "lecture_07": "54/54 pages are 720×540 pt.",
            "evidence": ["data/pdf_sources.json", "data/independent_observations.json"],
        },
        {
            "id": "white-ground",
            "claim": "The ground is white.",
            "verdict": "Confirmed",
            "lecture_07": "White fills are the dominant non-black ground; raster pages show a white slide field.",
            "evidence": ["data/pdf_statistics.json", "visual pages 1,3,16,21,47"],
        },
        {
            "id": "header-maroon",
            "claim": "A full-width maroon header bar uses #990000.",
            "verdict": "Confirmed",
            "lecture_07": "Header bar #990000 is present on 47/54 pages.",
            "evidence": ["data/page_chrome.json"],
        },
        {
            "id": "header-universal",
            "claim": "The maroon header appears on every slide.",
            "verdict": "Contradicted",
            "lecture_07": "Pages 2, 8, 10, 11, 12, 13, and 16 have no header bar and no wordmark.",
            "evidence": ["data/page_chrome.json"],
            "note": "These are figure-heavy code/data-flow pages. The color itself is unchanged when the bar is present.",
        },
        {
            "id": "wordmark-times-bold",
            "claim": "The header wordmark is Times New Roman Bold 12 pt white.",
            "verdict": "Contradicted",
            "lecture_07": "Page 1 wordmark is TimesNewRomanPSMT 12 pt white. Other header pages use GillSans 12 pt white. Times New Roman Bold is absent.",
            "evidence": ["data/page_chrome.json", "data/pdf_statistics.json"],
            "note": "PDF exporter difference remains Unverified as a cause: this file is Quartz/PowerPoint 2015; Extraction 01 PDF is Acrobat PDFMaker 2025.",
        },
        {
            "id": "footer-calibri-10",
            "claim": "The footer is Calibri about 10 pt black.",
            "verdict": "Confirmed",
            "lecture_07": "Calibri 10 pt black is the second-largest text combo (4374 chars).",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "page-number-calibri-bold",
            "claim": "The page number is Calibri Bold about 10 pt black.",
            "verdict": "Contradicted",
            "lecture_07": "Pages 2–54 use ArialNarrow-Bold 10 pt black. Page 1 has no page number.",
            "evidence": ["data/page_chrome.json"],
        },
        {
            "id": "title-calibri-bold-36",
            "claim": "Slide titles are Calibri Bold 36 pt black.",
            "verdict": "Confirmed",
            "lecture_07": "Calibri-Bold 36 pt black is a top combo (998 chars).",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "level1-calibri-bold-24",
            "claim": "Level-1 text is Calibri Bold 24 pt black.",
            "verdict": "Confirmed",
            "lecture_07": "Calibri-Bold 24 pt black is a top combo (958 chars).",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "level2-calibri-20",
            "claim": "Level-2 body text is Calibri 20 pt black.",
            "verdict": "Confirmed",
            "lecture_07": "Calibri 20 pt black is a top combo (2959 chars).",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "maroon-bullets",
            "claim": "Bullets are maroon #990000, often Wingdings.",
            "verdict": "Confirmed",
            "lecture_07": "Wingdings-Regular and Wingdings2 appear in #990000. Helvetica is painted at the same sizes and counts, consistent with PDF bullet substitution.",
            "evidence": ["data/pdf_statistics.json"],
            "note": "PDF cannot prove the authored bullet font when a substitute glyph is also recorded.",
        },
        {
            "id": "dimmed-agenda",
            "claim": "Inactive agenda items are dimmed gray while bullets stay maroon.",
            "verdict": "Confirmed",
            "lecture_07": "Agenda pages 3, 7, 14, 17, 32, 45, 54 use Calibri-Bold 20 pt #7F7F7F. Page 3 raster shows black current item and gray inactive items.",
            "evidence": ["data/pdf_statistics.json", "visual page 3"],
            "note": "The gray hex differs from Extraction 01's dominant #A6A6A6 / #C0C0C0. Role is confirmed; exact gray is not.",
        },
        {
            "id": "agenda-gray-hex",
            "claim": "Dimmed agenda text uses #A6A6A6 or #C0C0C0.",
            "verdict": "Contradicted",
            "lecture_07": "Dominant dimmed agenda color is #7F7F7F (478 chars). #A6A6A6 appears only 4 chars on page 29. #C0C0C0 is absent from text colors.",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "data-navy-000066",
            "claim": "Data, listings, and diagram rules use navy #000066.",
            "verdict": "Contradicted",
            "lecture_07": "#000066 is absent from text colors. Assembly and C listings are mostly black Courier. Diagram labels on pages 4–6 and 20 use #262699.",
            "evidence": ["data/pdf_statistics.json", "visual pages 4,16,46"],
        },
        {
            "id": "diagram-navy-role",
            "claim": "A navy-like color marks some diagram labels.",
            "verdict": "Extended",
            "lecture_07": "#262699 Calibri 24 pt labels Stack Pointer / Stack Top / Stack Bottom on pages 4, 5, 6, and 20.",
            "evidence": ["data/pdf_statistics.json"],
            "note": "Same semantic neighborhood as Extraction 01 navy, different hex. Not a listing color in this deck.",
        },
        {
            "id": "hyperlink-009999",
            "claim": "Hyperlinks use #009999.",
            "verdict": "Unverified",
            "lecture_07": "#009999 is absent. No hyperlink text was observed in the sampled pages.",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "courier-code",
            "claim": "Hex, C, and assembly use Courier New, often Bold.",
            "verdict": "Confirmed",
            "lecture_07": "CourierNewPS-BoldMT 18 pt black is the largest combo (4698 chars); CourierNewPSMT 18 pt black is third (3498 chars).",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "code-panel-gray",
            "claim": "Code / listing panels use light gray #F2F2F2.",
            "verdict": "Contradicted",
            "lecture_07": "#F2F2F2 appears 12 times, only on pages 32 and 54 as gray diagram panels. C and assembly panels are yellow or green.",
            "evidence": ["data/fill_page_coverage via page_chrome", "visual pages 8,16,46,47"],
        },
        {
            "id": "yellow-green-code-panels",
            "claim": "Procedure listings use yellow caller panels and green callee panels.",
            "verdict": "Context-specific",
            "lecture_07": "Yellow #F6F5BD covers 36 pages; green #D5F1CF covers 22 pages; #CCFFCC covers pages 8, 10–13, 16. These mark caller/callee or C vs assembly, not the gray listing panels of lecture 02.",
            "evidence": ["data/page_chrome.json", "visual pages 2,8,16,39,47"],
        },
        {
            "id": "yellow-highlight-cells",
            "claim": "Yellow #FFFF99 highlights memory or table cells.",
            "verdict": "Unverified",
            "lecture_07": "#FFFF99 is absent. Nearby yellows #F6F5BD and #FFFEB2 are used for code panels and stack frames.",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "mapping-green-pink",
            "claim": "Mapping cells use #CDF1C5 and #F1C7C7.",
            "verdict": "Extended",
            "lecture_07": "#CDF1C5 appears on stack-example pages 22–30 and 33. #F1C7C7 appears on procedure/register pages 19, 23–27, 29, 42. Nearby greens/pinks also appear.",
            "evidence": ["data/page_chrome.json"],
            "note": "The hexes recur, but the lecture-07 role is procedure identity and register class, not integer mapping columns.",
        },
        {
            "id": "lavender-boxes",
            "claim": "Lavender fills mark process boxes or cells.",
            "verdict": "Confirmed",
            "lecture_07": "Lavender fills #D6D6F4, #CBCCF3, and #D1D1F0 mark stack bodies, saved regions, and argument registers.",
            "evidence": ["data/page_chrome.json", "visual pages 4,15,20,41,42"],
            "note": "Role confirmed; dominant lecture-07 lavender is #D6D6F4 rather than #D1D1F0.",
        },
        {
            "id": "red-emphasis",
            "claim": "Red marks changed, highlighted, or annotated content.",
            "verdict": "Confirmed",
            "lecture_07": "#FF0000 text (675 chars) highlights current instructions, registers, and C conditions. #C00000 and #980002 also appear as darker reds.",
            "evidence": ["data/pdf_statistics.json", "visual pages 16,33,39,47"],
        },
        {
            "id": "ff0000-local-only",
            "claim": "#FF0000 is a local or infrequent mark.",
            "verdict": "Contradicted",
            "lecture_07": "#FF0000 is a major text color on 14 pages, used for current assembly lines, comments, and C conditions.",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "register-role-colors",
            "claim": "Register diagrams assign colors by ABI role.",
            "verdict": "Context-specific",
            "lecture_07": "Page 41: pink return, lavender arguments, yellow caller-saved. Page 42: green callee-saved, lavender rbp, pink rsp.",
            "evidence": ["visual pages 41,42"],
        },
        {
            "id": "stack-frame-colors",
            "claim": "Stack-frame diagrams use lavender saved/local regions and gray optional regions.",
            "verdict": "Context-specific",
            "lecture_07": "Pages 20, 32, 54 and the 21–31 call-chain sequence use lavender stack bodies, yellow/green/pink live frames, and gray inactive frames.",
            "evidence": ["visual pages 20,21,29,32,54"],
        },
        {
            "id": "table-maroon-header",
            "claim": "Register tables use a maroon header and pink body rows.",
            "verdict": "Context-specific",
            "lecture_07": "Pages 33 and 47 show maroon table headers and pink/beige rows.",
            "evidence": ["visual pages 33,47", "data/page_chrome.json fills DECBCB/EFE7E7"],
        },
        {
            "id": "green-dataflow-arrows",
            "claim": "Green arrows mark data movement.",
            "verdict": "Context-specific",
            "lecture_07": "Fill #008000 appears on pages 2 and 10–13, matching green data-flow arrows on those figure pages.",
            "evidence": ["data/page_chrome.json"],
        },
        {
            "id": "theme-declared-values",
            "claim": "Theme accent2, hlink, and master fonts can be read from the source.",
            "verdict": "Unverified",
            "lecture_07": "This validation uses the PDF only. Theme XML, declared masters, and authored hyperlink color are not available from the PDF.",
            "evidence": ["data/pdf_sources.json"],
        },
        {
            "id": "monaco-substitution",
            "claim": "Monaco in PPTX is substituted to Courier New Bold in PDF.",
            "verdict": "Unverified",
            "lecture_07": "PDF shows Courier New. Whether any authored runs were Monaco cannot be checked without parsing the PPTX, which this round does not use as the validation source.",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "near-hex-palette",
            "claim": "Lecture-02 fill hexes are the course-wide exact palette.",
            "verdict": "Extended",
            "lecture_07": "Lecture 07 uses nearby but distinct fills: #F6F5BD vs #FFFF99, #D5F1CF/#CCFFCC vs #CDF1C5, #D6D6F4 vs #D1D1F0, #DECBCB/#EFE7E7 vs #F1C7C7.",
            "evidence": ["data/pdf_statistics.json"],
            "note": "PDF painting and exporter rounding can shift hex values. Exact identity across exporters is Unverified.",
        },
        {
            "id": "calibri-hierarchy",
            "claim": "The Calibri title / L1 / L2 / footer hierarchy holds.",
            "verdict": "Confirmed",
            "lecture_07": "36 / 24 / 20 / 10 pt Calibri roles recur as top combinations.",
            "evidence": ["data/pdf_statistics.json"],
        },
        {
            "id": "figure-text-18",
            "claim": "Figure and listing text is typically 16–18 pt.",
            "verdict": "Confirmed",
            "lecture_07": "18 pt is the dominant size (10289 chars), mostly Courier listings plus some Calibri labels.",
            "evidence": ["data/pdf_statistics.json"],
        },
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--observations", required=True)
    parser.add_argument("--extraction-stats", required=True)
    parser.add_argument("--extraction-tokens", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    observations = load(Path(args.observations))
    extraction_stats = load(Path(args.extraction_stats))
    extraction_tokens = load(Path(args.extraction_tokens))
    findings = classify()
    by_verdict: dict[str, list[str]] = {}
    for item in findings:
        by_verdict.setdefault(item["verdict"], []).append(item["id"])

    lecture_07_colors = dict_from_pairs(observations["text_colors_by_chars"])
    lecture_02_colors = dict_from_pairs(extraction_stats["text_colors_by_chars"])
    comparison = {
        "method": "compare_after_independent_extract",
        "lecture_07_source": observations["source"]["pdf"],
        "lecture_07_page_count": observations["source"]["page_count"],
        "extraction_01_tokens_header": extraction_tokens["observed_stable"]["canvas"][
            "header_bar"
        ],
        "extraction_01_tokens_data_navy": extraction_tokens["observed_stable"]["accent"][
            "data_navy"
        ],
        "shared_text_colors": sorted(set(lecture_07_colors) & set(lecture_02_colors)),
        "lecture_07_only_text_colors": sorted(set(lecture_07_colors) - set(lecture_02_colors)),
        "lecture_02_only_text_colors": sorted(set(lecture_02_colors) - set(lecture_07_colors)),
        "findings": findings,
        "counts_by_verdict": {key: len(value) for key, value in by_verdict.items()},
        "ids_by_verdict": by_verdict,
        "revision_suggestions": [
            "Treat the maroon header as the default chrome, not a universal per-slide requirement.",
            "Do not treat Times New Roman Bold as the only observed wordmark face.",
            "Do not treat Calibri Bold as the only observed page-number face.",
            "Do not treat #000066 as the course-wide data navy; record #262699 as a lecture-07 diagram navy.",
            "Keep gray code panels as a lecture-02 pattern; add yellow/green caller-callee panels as a procedures pattern.",
            "Promote #FF0000 from a local mark to a recurring highlight color, while keeping darker reds.",
            "Record dimmed-agenda gray as a role with lecture-specific hex values.",
            "Keep exact fill hex identity Unverified across PDF exporters until a same-exporter pair is compared.",
            "Leave hyperlink color Unverified for this lecture.",
        ],
    }
    json_dump(Path(args.out), comparison)
    print(
        "findings="
        + str(len(findings))
        + " "
        + " ".join(f"{k}={v}" for k, v in comparison["counts_by_verdict"].items())
    )


if __name__ == "__main__":
    main()
