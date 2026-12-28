#!/usr/bin/env python3
"""Extract fonts, sizes, and colors from a CSAPP lecture PDF."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber
from pypdf import PdfReader

from ooxml import sha256_file


def json_dump(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def normalize_color(value):
    if value is None:
        return None
    if isinstance(value, (int, float)):
        gray = int(round(float(value) * 255))
        return f"{gray:02X}{gray:02X}{gray:02X}"
    if isinstance(value, (list, tuple)):
        if len(value) == 1:
            gray = int(round(float(value[0]) * 255))
            return f"{gray:02X}{gray:02X}{gray:02X}"
        if len(value) >= 3:
            rgb = [int(round(float(c) * 255)) for c in value[:3]]
            return "".join(f"{c:02X}" for c in rgb)
    return str(value)


def strip_subset(fontname: str | None) -> str | None:
    if not fontname:
        return None
    if "+" in fontname:
        return fontname.split("+", 1)[1]
    return fontname


def extract_pdf(pdf_path: str) -> dict:
    reader = PdfReader(pdf_path)
    meta = reader.metadata or {}
    sources = {
        "pdf": {
            "filename": Path(pdf_path).name,
            "sha256": sha256_file(pdf_path),
            "bytes": Path(pdf_path).stat().st_size,
        },
        "page_count": len(reader.pages),
        "metadata": {str(k): (str(v) if v is not None else None) for k, v in meta.items()},
        "page_boxes": [],
    }

    page_fonts = []
    for index, page in enumerate(reader.pages, start=1):
        box = page.mediabox
        sources["page_boxes"].append(
            {"page": index, "width": float(box.width), "height": float(box.height)}
        )
        fonts = []
        resources = page.get("/Resources") or {}
        font_dict = resources.get("/Font") or {}
        if hasattr(font_dict, "items"):
            for key, value in font_dict.items():
                obj = value.get_object()
                fonts.append(
                    {
                        "resource": str(key),
                        "base_font": str(obj.get("/BaseFont")) if obj.get("/BaseFont") else None,
                        "subtype": str(obj.get("/Subtype")) if obj.get("/Subtype") else None,
                    }
                )
        page_fonts.append({"page": index, "fonts": fonts})

    plumber = pdfplumber.open(pdf_path)
    pages = []
    font_chars = Counter()
    size_chars = Counter()
    color_chars = Counter()
    combo_chars = Counter()
    fill_rects = Counter()
    stroke_rects = Counter()
    curve_strokes = Counter()
    line_strokes = Counter()
    font_pages = defaultdict(set)
    color_pages = defaultdict(set)
    try:
        for index, page in enumerate(plumber.pages, start=1):
            chars = page.chars or []
            page_font = Counter()
            page_size = Counter()
            page_color = Counter()
            for char in chars:
                font = strip_subset(char.get("fontname"))
                size = round(float(char.get("size") or 0), 2)
                color = normalize_color(char.get("non_stroking_color"))
                page_font[font] += 1
                page_size[size] += 1
                page_color[color] += 1
                font_chars[font] += 1
                size_chars[size] += 1
                color_chars[color] += 1
                combo_chars[f"{font} | {size}pt | {color}"] += 1
                font_pages[font].add(index)
                color_pages[color].add(index)
            rect_fills = Counter()
            for rect in page.rects or []:
                fill = normalize_color(rect.get("non_stroking_color"))
                stroke = normalize_color(rect.get("stroking_color"))
                if fill:
                    fill_rects[fill] += 1
                    rect_fills[fill] += 1
                if stroke:
                    stroke_rects[stroke] += 1
            for curve in page.curves or []:
                stroke = normalize_color(curve.get("stroking_color"))
                fill = normalize_color(curve.get("non_stroking_color"))
                if stroke:
                    curve_strokes[stroke] += 1
                if fill:
                    fill_rects[fill] += 1
            for line in page.lines or []:
                stroke = normalize_color(line.get("stroking_color"))
                if stroke:
                    line_strokes[stroke] += 1
            pages.append(
                {
                    "page": index,
                    "width": page.width,
                    "height": page.height,
                    "char_count": len(chars),
                    "rect_count": len(page.rects or []),
                    "curve_count": len(page.curves or []),
                    "line_count": len(page.lines or []),
                    "fonts_by_chars": page_font.most_common(),
                    "sizes_by_chars": page_size.most_common(),
                    "text_colors_by_chars": page_color.most_common(),
                    "rect_fills_by_count": rect_fills.most_common(),
                }
            )
    finally:
        plumber.close()

    statistics = {
        "fonts_by_chars": font_chars.most_common(),
        "font_page_coverage": {k: sorted(v) for k, v in font_pages.items()},
        "sizes_by_chars": [[str(k), v] for k, v in size_chars.most_common()],
        "text_colors_by_chars": color_chars.most_common(),
        "text_color_page_coverage": {k: sorted(v) for k, v in color_pages.items()},
        "top_combos_by_chars": combo_chars.most_common(50),
        "rect_and_curve_fills_by_count": fill_rects.most_common(),
        "rect_strokes_by_count": stroke_rects.most_common(),
        "curve_strokes_by_count": curve_strokes.most_common(),
        "line_strokes_by_count": line_strokes.most_common(),
    }
    return {
        "sources": sources,
        "page_fonts": page_fonts,
        "pages": pages,
        "statistics": statistics,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = Path(args.out)
    result = extract_pdf(args.pdf)
    json_dump(out / "pdf_sources.json", result["sources"])
    json_dump(out / "pdf_page_fonts.json", result["page_fonts"])
    json_dump(out / "pdf_pages.json", result["pages"])
    json_dump(out / "pdf_statistics.json", result["statistics"])
    print(f"pages={result['sources']['page_count']} fonts={len(result['statistics']['fonts_by_chars'])}")


if __name__ == "__main__":
    main()
