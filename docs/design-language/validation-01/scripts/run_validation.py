#!/usr/bin/env python3
"""Run Validation 01: independent PDF extract, then compare with Extraction 01."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
EXTRACTION = ROOT.parent / "extraction-01"


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    args = parser.parse_args()
    data = ROOT / "data"
    data.mkdir(parents=True, exist_ok=True)
    run(
        [
            sys.executable,
            str(SCRIPTS / "observe_pdf.py"),
            "--pdf",
            args.pdf,
            "--out",
            str(data),
        ]
    )
    run(
        [
            sys.executable,
            str(SCRIPTS / "compare.py"),
            "--observations",
            str(data / "independent_observations.json"),
            "--extraction-stats",
            str(EXTRACTION / "data" / "pdf_statistics.json"),
            "--extraction-tokens",
            str(EXTRACTION / "data" / "tokens.json"),
            "--out",
            str(data / "comparison.json"),
        ]
    )


if __name__ == "__main__":
    main()
