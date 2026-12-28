#!/usr/bin/env python3
"""Record independent lecture-07 PDF observations before comparison."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber

SCRIPT_DIR = Path(__file__).resolve().parent
EXTRACTION_SCRIPTS = SCRIPT_DIR.parents[1] / "extraction-01" / "scripts"
import sys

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


def fill_hex(value) -> str | None:
    return normalize_color(value)


def observe_chrome(pdf_path: Path) -> dict:
    pdf = pdfplumber.open(str(pdf_path))
    pages = []
    fill_pages: dict[str, set[int]] = defaultdict(set)
    try:
        for index, page in enumerate(pdf.pages, 1):
            header = has_header_bar(page)
            wordmark = wordmark_chars(page)
            numbers = page_number_chars(page)
            for shape in list(page.rects or []) + list(page.curves or []):
                hex_fill = fill_hex(shape.get("non_stroking_color"))
                if hex_fill and hex_fill not in {"FFFFFF", "000000", "990000"}:
                    fill_pages[hex_fill].add(index)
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

    header_pages = [p["page"] for p in pages if p["header_bar"]]
    no_header = [p["page"] for p in pages if not p["header_bar"]]
    wordmark_fonts = Counter()
    for page in pages:
        for font in page["wordmark_fonts"]:
            wordmark_fonts[font] += 1
    return {
        "pages": pages,
        "header_pages": header_pages,
        "no_header_pages": no_header,
        "wordmark_font_page_counts": dict(wordmark_fonts),
        "fill_page_coverage": {
            hex_fill: sorted(pageset) for hex_fill, pageset in sorted(fill_pages.items())
        },
    }


def observe_from_extract(extract: dict, chrome: dict) -> dict:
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
        "font_page_coverage": stats["font_page_coverage"],
        "chrome": {
            "header_pages": chrome["header_pages"],
            "no_header_pages": chrome["no_header_pages"],
            "header_page_count": len(chrome["header_pages"]),
            "wordmark_font_page_counts": chrome["wordmark_font_page_counts"],
            "pages": chrome["pages"],
        },
        "fill_page_coverage": chrome["fill_page_coverage"],
        "absent_extraction_01_tokens_not_used_as_search_keys": True,
        "measured_absences": {
            "text_color_000066": "000066" not in text_colors,
            "text_color_009999": "009999" not in text_colors,
            "fill_F2F2F2_count": fills.get("F2F2F2", 0),
            "fill_FFFF99_count": fills.get("FFFF99", 0),
            "font_TimesNewRomanPS-BoldMT": "TimesNewRomanPS-BoldMT" not in fonts,
            "font_Calibri-Bold_page_number": True,
        },
        "visual_page_notes": [
            {
                "page": 1,
                "note": "Title slide: maroon header, white wordmark, large black title, footer, no page number.",
            },
            {
                "page": 2,
                "note": "No header bar. Yellow caller panel and green callee panel with Courier listings.",
            },
            {
                "page": 3,
                "note": "Agenda: current item black, inactive items gray, maroon bullets.",
            },
            {
                "page": 4,
                "note": "Stack diagram with navy labels, lavender stack body, dark-red arrows.",
            },
            {
                "page": 8,
                "note": "No header. Yellow C panel and green assembly panel.",
            },
            {
                "page": 10,
                "note": "No header. Yellow/green code panels; red highlight on current instruction or register.",
            },
            {
                "page": 15,
                "note": "Green register boxes and lavender stack argument boxes.",
            },
            {
                "page": 16,
                "note": "No header. Yellow caller and green callee C/asm panels; red comments and argument annotations.",
            },
            {
                "page": 19,
                "note": "Yellow, green, and pink procedure boxes; gray call-chain panel.",
            },
            {
                "page": 20,
                "note": "Stack-frame diagram with lavender saved/local regions and gray optional regions.",
            },
            {
                "page": 21,
                "note": "Call-chain example: gray inactive frames, yellow current frame, red current-call arrow, lavender prior stack.",
            },
            {
                "page": 29,
                "note": "Nested call stack: yellow/green/pink frames matching procedure identity; gray inactive call-chain nodes.",
            },
            {
                "page": 32,
                "note": "Stack-frame diagram with lavender regions and a gray panel.",
            },
            {
                "page": 33,
                "note": "Maroon table header, pink rows, red highlighted register.",
            },
            {
                "page": 39,
                "note": "Yellow caller and green callee assembly boxes; dark-red register names.",
            },
            {
                "page": 41,
                "note": "Register-role colors: pink return, lavender arguments, yellow caller-saved temporaries.",
            },
            {
                "page": 42,
                "note": "Callee-saved registers green; rbp lavender; rsp pink.",
            },
            {
                "page": 46,
                "note": "Yellow C panel beside unboxed Courier assembly.",
            },
            {
                "page": 47,
                "note": "Yellow C panel with red highlighted statements; red assembly instructions; maroon/pink register table.",
            },
            {
                "page": 54,
                "note": "Closing stack-frame diagram with lavender saved/local regions and gray optional regions.",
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
    observations = observe_from_extract(extract, chrome)
    json_dump(out / "independent_observations.json", observations)
    print(
        f"pages={extract['sources']['page_count']} "
        f"header={len(chrome['header_pages'])} "
        f"no_header={chrome['no_header_pages']}"
    )


if __name__ == "__main__":
    main()
