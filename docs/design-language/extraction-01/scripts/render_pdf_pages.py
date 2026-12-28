#!/usr/bin/env python3
"""Optional macOS helper: rasterize PDF pages for visual cross-check.

Rendered lecture pages are research intermediates. Do not commit them.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def render(pdf_path: str, out_dir: Path, pages: list[int] | None, scale: int = 2) -> None:
    from AppKit import (
        NSBitmapImageRep,
        NSCalibratedRGBColorSpace,
        NSColor,
        NSGraphicsContext,
        NSMakeRect,
        NSRectFill,
        NSPDFImageRep,
    )
    from Foundation import NSData

    data = NSData.dataWithContentsOfFile_(pdf_path)
    rep = NSPDFImageRep.imageRepWithData_(data)
    count = int(rep.pageCount())
    selected = pages or list(range(1, count + 1))
    out_dir.mkdir(parents=True, exist_ok=True)
    width, height = int(720 * scale), int(540 * scale)
    for number in selected:
        if number < 1 or number > count:
            raise SystemExit(f"page {number} out of range 1..{count}")
        rep.setCurrentPage_(number - 1)
        bmp = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
            None, width, height, 8, 4, True, False, NSCalibratedRGBColorSpace, 0, 0
        )
        NSGraphicsContext.saveGraphicsState()
        ctx = NSGraphicsContext.graphicsContextWithBitmapImageRep_(bmp)
        NSGraphicsContext.setCurrentContext_(ctx)
        NSColor.whiteColor().set()
        NSRectFill(NSMakeRect(0, 0, width, height))
        rep.drawInRect_(NSMakeRect(0, 0, width, height))
        NSGraphicsContext.restoreGraphicsState()
        png = bmp.representationUsingType_properties_(4, None)
        target = out_dir / f"page-{number:02d}.png"
        png.writeToFile_atomically_(str(target), True)
        print(target)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--pages", help="Comma-separated 1-based page numbers")
    parser.add_argument("--scale", type=int, default=2)
    args = parser.parse_args()
    pages = [int(p) for p in args.pages.split(",")] if args.pages else None
    render(args.pdf, Path(args.out), pages, args.scale)


if __name__ == "__main__":
    main()
