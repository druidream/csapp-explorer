#!/usr/bin/env python3
"""Reproduce the CSAPP Design Language Extraction 01 datasets."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE.parent / "data"


def run(script: str, extra: list[str]) -> None:
    cmd = [sys.executable, str(HERE / script), *extra]
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pptx", required=True)
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    run("extract_pptx.py", ["--pptx", args.pptx, "--out", str(out)])
    run("extract_pdf.py", ["--pdf", args.pdf, "--out", str(out)])
    run("write_tokens.py", ["--data", str(out)])


if __name__ == "__main__":
    main()
