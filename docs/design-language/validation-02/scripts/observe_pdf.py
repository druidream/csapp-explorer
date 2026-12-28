#!/usr/bin/env python3
"""Record independent lecture-17 PDF observations before comparison."""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber

SCRIPT_DIR = Path(__file__).resolve().parent
EXTRACTION_SCRIPTS = SCRIPT_DIR.parents[1] / "extraction-01" / "scripts"
sys.path.insert(0, str(EXTRACTION_SCRIPTS))
from extract_pdf import extract_pdf, json_dump, normalize_color  # noqa: E402


def wordmark_chars(page) -> list[dict]:
    return [c for c in page.chars if c["top"] < 20 and c["x0"] > 600]


def page_number_chars(page) -> list[dict]:
    return [c for c in page.chars if c["top"] > 510 and c["x0"] > 680]


def has_header_bar(page) -> bool:
    for rect in page.rects or []:
        fill = normalize_color(rect.get("non_stroking_color"))
        if (
            fill == "990000"
            and rect.get("width", 0) > 700
            and rect.get("height", 0) < 30
            and rect.get("top", 99) < 5
        ):
            return True
    return False


def observe_chrome(pdf_path: Path) -> dict:
    pdf = pdfplumber.open(str(pdf_path))
    pages = []
    fill_pages: dict[str, set[int]] = defaultdict(set)
    stroke_pages: dict[str, set[int]] = defaultdict(set)
    try:
        for index, page in enumerate(pdf.pages, 1):
            header = has_header_bar(page)
            wordmark = wordmark_chars(page)
            numbers = page_number_chars(page)
            for shape in list(page.rects or []) + list(page.curves or []):
                hex_fill = normalize_color(shape.get("non_stroking_color"))
                if hex_fill and hex_fill not in {"FFFFFF", "000000", "990000"}:
                    fill_pages[hex_fill].add(index)
                hex_stroke = normalize_color(shape.get("stroking_color"))
                if hex_stroke:
                    stroke_pages[hex_stroke].add(index)
            for line in page.lines or []:
                hex_stroke = normalize_color(line.get("stroking_color"))
                if hex_stroke:
                    stroke_pages[hex_stroke].add(index)
            pages.append(
                {
                    "page": index,
                    "header_bar": header,
                    "wordmark_present": bool(wordmark),
                    "wordmark_fonts": sorted(
                        {c["fontname"].split("+")[-1] for c in wordmark}
                    ),
                    "wordmark_sizes": sorted({round(c["size"], 2) for c in wordmark}),
                    "wordmark_colors": sorted(
                        {
                            normalize_color(c.get("non_stroking_color"))
                            for c in wordmark
                            if normalize_color(c.get("non_stroking_color"))
                        }
                    ),
                    "page_number_text": "".join(c["text"] for c in numbers).strip(),
                    "page_number_fonts": sorted(
                        {c["fontname"].split("+")[-1] for c in numbers}
                    ),
                    "page_number_sizes": sorted({round(c["size"], 2) for c in numbers}),
                }
            )
    finally:
        pdf.close()

    return {
        "pages": pages,
        "header_pages": [p["page"] for p in pages if p["header_bar"]],
        "no_header_pages": [p["page"] for p in pages if not p["header_bar"]],
        "wordmark_font_page_counts": dict(
            Counter(font for page in pages for font in page["wordmark_fonts"])
        ),
        "fill_page_coverage": {
            hex_fill: sorted(pageset) for hex_fill, pageset in sorted(fill_pages.items())
        },
        "stroke_page_coverage": {
            hex_stroke: sorted(pageset)
            for hex_stroke, pageset in sorted(stroke_pages.items())
        },
    }


def color_text_samples(pdf_path: Path) -> dict:
    pdf = pdfplumber.open(str(pdf_path))
    samples = {}
    try:
        for index, page in enumerate(pdf.pages, 1):
            by_color: dict[str, list] = defaultdict(list)
            for char in page.chars:
                hex_color = normalize_color(char.get("non_stroking_color"))
                if hex_color and hex_color not in {"000000", "FFFFFF"}:
                    by_color[hex_color].append(char)
            if not by_color:
                continue
            samples[str(index)] = {}
            for hex_color, chars in sorted(by_color.items()):
                samples[str(index)][hex_color] = {
                    "chars": len(chars),
                    "text": "".join(c["text"] for c in chars)[:160],
                    "fonts": Counter(
                        c["fontname"].split("+")[-1] for c in chars
                    ).most_common(),
                    "sizes": Counter(round(c["size"], 2) for c in chars).most_common(),
                }
    finally:
        pdf.close()
    return samples


def observe_from_extract(extract: dict, chrome: dict, samples: dict) -> dict:
    stats = extract["statistics"]
    sources = extract["sources"]
    text_colors = dict(stats["text_colors_by_chars"])
    fills = dict(stats["rect_and_curve_fills_by_count"])
    fonts = dict(stats["fonts_by_chars"])
    return {
        "method": "independent_pdf_extract_then_geometry",
        "comparison_deferred": True,
        "source": sources,
        "canvas": {
            "page_count": sources["page_count"],
            "width_pt": 720.0,
            "height_pt": 540.0,
            "aspect": "4:3",
        },
        "fonts_by_chars": stats["fonts_by_chars"],
        "sizes_by_chars": stats["sizes_by_chars"],
        "text_colors_by_chars": stats["text_colors_by_chars"],
        "text_color_page_coverage": stats["text_color_page_coverage"],
        "top_combos_by_chars": stats["top_combos_by_chars"],
        "fills_by_count": stats["rect_and_curve_fills_by_count"],
        "line_strokes_by_count": stats["line_strokes_by_count"],
        "rect_strokes_by_count": stats["rect_strokes_by_count"],
        "curve_strokes_by_count": stats["curve_strokes_by_count"],
        "font_page_coverage": stats["font_page_coverage"],
        "chrome": {
            "header_pages": chrome["header_pages"],
            "no_header_pages": chrome["no_header_pages"],
            "header_page_count": len(chrome["header_pages"]),
            "wordmark_font_page_counts": chrome["wordmark_font_page_counts"],
            "pages": chrome["pages"],
        },
        "fill_page_coverage": chrome["fill_page_coverage"],
        "stroke_page_coverage": chrome["stroke_page_coverage"],
        "nonblack_text_samples": samples,
        "measured_absences": {
            "text_color_009999": "009999" not in text_colors,
            "text_color_262699": "262699" not in text_colors,
            "font_GillSans": "GillSans" not in fonts,
            "font_Courier_chars": fonts.get("CourierNewPS-BoldMT", 0)
            + fonts.get("CourierNewPSMT", 0),
            "fill_FFFF99": fills.get("FFFF99", 0),
            "fill_D1D1F0": fills.get("D1D1F0", 0),
            "fill_ADADEB": fills.get("ADADEB", 0),
        },
        "visual_page_notes": [
            {
                "page": 1,
                "note": "Title slide: maroon header, white wordmark, large black title, footer, page number 1.",
            },
            {
                "page": 2,
                "note": "Agenda: current item black, inactive items gray, maroon bullets.",
            },
            {
                "page": 3,
                "note": "Physical addressing diagram: pink CPU box, gray selected memory cells, dark-green memory labels.",
            },
            {
                "page": 4,
                "note": "Virtual addressing diagram: pink CPU, green MMU, gray chip panel, dark-green memory labels.",
            },
            {
                "page": 8,
                "note": "Defined terms in dark-red italic. Cached pages lavender; uncached/unallocated pale cells.",
            },
            {
                "page": 9,
                "note": "Outline slide. Dark-red italic emphasis on 10x and 10,000x. Three bullet levels.",
            },
            {
                "page": 10,
                "note": "Page-table diagram: navy PTE values and strokes, lavender valid/cached rows, gray invalid rows.",
            },
            {
                "page": 16,
                "note": "Page-fault diagram with navy mapping lines. Bright-red 'Key point' and defined term.",
            },
            {
                "page": 18,
                "note": "Outline slide. Dark-red italic defined terms working set and Thrashing.",
            },
            {
                "page": 20,
                "note": "Address-space mapping: lavender pages, gray italic space labels.",
            },
            {
                "page": 22,
                "note": "Linux address-space diagram: pink kernel, green stack/heap/libraries, lavender data, yellow text, gray unused/gaps.",
            },
            {
                "page": 24,
                "note": "Permission table: pink No, green Yes, lavender mapped addresses.",
            },
            {
                "page": 28,
                "note": "Translation diagram: pink PTBR, green VPN/PPN fields, lavender offset, maroon callout text.",
            },
            {
                "page": 32,
                "note": "Outline slide. Dark-red italic defined term Translation Lookaside Buffer.",
            },
            {
                "page": 36,
                "note": "Multi-level page tables: yellow level-1 table, green level-2 tables.",
            },
            {
                "page": 37,
                "note": "Two-level hierarchy: navy outlines, pink null PTEs, green allocated pages, yellow gaps.",
            },
            {
                "page": 39,
                "note": "Summary outline with maroon bullets and Calibri hierarchy.",
            },
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = Path(args.out)
    extract = extract_pdf(args.pdf)
    json_dump(out / "pdf_sources.json", extract["sources"])
    json_dump(out / "pdf_page_fonts.json", extract["page_fonts"])
    json_dump(out / "pdf_pages.json", extract["pages"])
    json_dump(out / "pdf_statistics.json", extract["statistics"])
    chrome = observe_chrome(Path(args.pdf))
    json_dump(out / "page_chrome.json", chrome)
    samples = color_text_samples(Path(args.pdf))
    json_dump(out / "text_color_samples.json", samples)
    observations = observe_from_extract(extract, chrome, samples)
    json_dump(out / "independent_observations.json", observations)
    print(
        f"pages={extract['sources']['page_count']} "
        f"header={len(chrome['header_pages'])} "
        f"no_header={chrome['no_header_pages']}"
    )


if __name__ == "__main__":
    main()
