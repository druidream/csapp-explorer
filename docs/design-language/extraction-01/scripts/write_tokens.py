#!/usr/bin/env python3
"""Build a compact token file from extraction statistics.

Tokens here are researcher labels for reuse. They are not claimed as
author-declared names unless the source files actually declare them.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_DATA = HERE.parent / "data"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(DEFAULT_DATA))
    args = parser.parse_args()
    data = Path(args.data)
    pptx_stats = load(data / "pptx_statistics.json")
    pdf_stats = load(data / "pdf_statistics.json")
    declared = load(data / "pptx_declared.json")
    sources = {
        "pptx": load(data / "pptx_sources.json"),
        "pdf": load(data / "pdf_sources.json"),
    }
    theme2 = declared["themes"]["ppt/theme/theme2.xml"]
    tokens = {
        "status": "extraction-01",
        "scope": "Single lecture deck: Bits, Bytes, and Integers",
        "sources": sources,
        "declared_theme_content_master": {
            "theme_part": "ppt/theme/theme2.xml",
            "colors": theme2["colors"],
            "fonts": theme2["fonts"],
        },
        "observed_stable": {
            "canvas": {"background": "FFFFFF", "header_bar": "990000", "header_wordmark": "FFFFFF"},
            "text": {
                "primary": "000000",
                "inverse": "FFFFFF",
                "muted_agenda": "A6A6A6",
                "muted_secondary_agenda": "C0C0C0",
                "link": "009999",
            },
            "accent": {
                "bullet_and_header": "990000",
                "data_navy": "000066",
                "emphasis_red": "C00000",
                "annotation_red": "CC0000",
            },
            "fills": {
                "code_panel": "F2F2F2",
                "cell_yellow": "FFFF99",
                "map_positive": "CDF1C5",
                "map_negative": "F1C7C7",
                "sign_or_carry": "EFBFBF",
                "diagram_lavender": "D1D1F0",
                "weight_gray": "F2F2F2",
            },
        },
        "observed_local": {
            "number_line": "FF0000",
            "warning_banner": "FFC000",
            "callout_fill": "C00000",
            "signal_band": "00FF99",
            "shift_changed_bit": "CC0000",
            "example_label_gray": "909090",
        },
        "typography_observed_pdf": {
            "fonts_by_chars": pdf_stats["fonts_by_chars"],
            "sizes_by_chars": pdf_stats["sizes_by_chars"][:12],
        },
        "typography_observed_pptx_slide_text": {
            "fonts_by_chars": pptx_stats["slide_text"]["fonts_by_chars"],
            "sizes_by_chars": pptx_stats["slide_text"]["sizes_by_chars"][:12],
        },
        "notes": [
            "Token names are extraction labels for downstream reuse.",
            "Theme accent2 is declared as 333399; observed data navy in this deck is 000066.",
            "PPTX declares Monaco on some operator runs; the PDF renders Courier New Bold.",
        ],
    }
    out = data / "tokens.json"
    out.write_text(json.dumps(tokens, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
