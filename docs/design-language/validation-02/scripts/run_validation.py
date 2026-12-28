#!/usr/bin/env python3
"""Run Validation 02: independent PDF extract, then compare with prior research."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
DESIGN = ROOT.parent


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
            str(DESIGN / "extraction-01" / "data" / "pdf_statistics.json"),
            "--validation-01-stats",
            str(DESIGN / "validation-01" / "data" / "pdf_statistics.json"),
            "--out-dir",
            str(data),
        ]
    )


if __name__ == "__main__":
    main()
