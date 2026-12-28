"""Create the fixed wordmark from two SIL OFL typefaces.
Only needed when intentionally updating the brand artwork; not a site build.
Requires fontTools + Pillow and paths to Carlito Bold and Liberation Mono Bold.
"""
import argparse
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[3]

def glyph_paths(path, text, px, x, baseline, tracking):
    font = TTFont(path)
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = px / font["head"].unitsPerEm
    metrics = ImageFont.truetype(str(path), 1000)
    paths = []
    for i, ch in enumerate(text):
        # Pair kerning measured from the high-resolution face, then tracked
        # uniformly. Paths have no dependency on platform font resolution.
        pos = x + (metrics.getlength(text[:i+1]) - metrics.getlength(ch)) * px / 1000 + i * tracking
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.3f}".rstrip("0").rstrip(".") or "0")
        glyphs[cmap[ord(ch)]].draw(TransformPen(pen, (scale, 0, 0, -scale, pos, baseline)))
        if pen.getCommands():
            paths.append(pen.getCommands())
    return " ".join(paths)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--carlito", type=Path, required=True)
    parser.add_argument("--mono", type=Path, required=True)
    args = parser.parse_args()
    # Match the approved desktop specimen (20.32 px type; 148.06 x 24.38 box).
    mark = glyph_paths(args.mono, "<>", 13.44, 0, 17.0, -.244)
    name = glyph_paths(args.carlito, "CSAPP Explorer", 20.32, 22.35, 18.0, -.244)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 148.0625 24.375" width="148.0625" height="24.375">
  <title>CSAPP Explorer</title>
  <!-- Original artwork derived from Carlito Bold and Liberation Mono Bold, SIL OFL 1.1. -->
  <path fill="#ffffff" opacity=".93" d="{mark}"/>
  <path fill="#ffffff" d="{name}"/>
</svg>
'''
    (ROOT / "site/assets/wordmark.svg").write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
