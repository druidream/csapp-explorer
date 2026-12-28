"""Build one self-contained, interactive review artifact from existing site code.

Only the asset transport changes: CSS is inlined and original ES modules use
data URLs. The stack trace URL is adapted to a data URL with the identical
checked-in JSON bytes. Do not copy files into site/.
"""
import base64
import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import urljoin

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SITE = ROOT / "site"
BASE = "https://druidream.github.io/csapp-explorer/"
PAGES = [
    ("home", "", "Home", "Identity · title, chrome, original hierarchy figure"),
    ("integer", "explorations/integer/", "Integer Representation", "L02 · same pattern, two readings; sign and data"),
    ("stack", "explorations/stack-frame/", "Stack Frame", "L07 · caller/callee, current instruction, registers and stack"),
    ("memory", "explorations/memory-layout/", "Memory Layout", "L08 · independently assigned field colors and padding")
]


def data_url(raw: bytes, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


def file_bytes(path: Path) -> bytes:
    path = path.resolve()
    if not path.is_relative_to(SITE.resolve()):
        raise ValueError(f"External asset is not part of site: {path}")
    return path.read_bytes()


def module_url(path: Path) -> str:
    source = file_bytes(path).decode("utf-8")
    # Imports stay ES modules; only their addresses are changed.
    def resolve_import(match):
        return match[1] + module_url(path.parent / match[2]) + match[3]
    source = re.sub(r'^(import[^\n]+\sfrom\s+")([^"\n]+)(")', resolve_import, source, flags=re.M)
    if 'new URL("./trace.json", import.meta.url)' in source:
        encoded = data_url(file_bytes(path.parent / "trace.json"), "application/json")
        source = source.replace('new URL("./trace.json", import.meta.url)', json.dumps(encoded))
    assert 'import.meta.url' not in source, f"Unresolved module transport: {path}"
    return data_url(source.encode("utf-8"), "text/javascript")


def build_page(language: str, location: str) -> str:
    relative = ("ja/" if language == "ja" else "") + location
    path = SITE / relative / "index.html"
    source = file_bytes(path).decode("utf-8")
    # Keep original content, DOM order, access labels and controllers.
    def inline_css(match):
        css = file_bytes(path.parent / match[1]).decode("utf-8")
        return "<style>" + css.replace("</style", "<\\/style") + "</style>"
    source = re.sub(r'<link rel="stylesheet" href="([^"]+)">', inline_css, source)
    source = re.sub(r'<script type="module" src="([^"]+)"></script>',
                    lambda m: '<script type="module" src="' + module_url(path.parent / m[1]) + '"></script>', source)
    # Links are the only other transport adaptation. Local fragments remain
    # accessible (e.g. skip-to-content); navigation/source links explicitly
    # open the real site in another tab. The review shell switches specimens.
    def live_link(match):
        target = html.unescape(match[1])
        if target.startswith("#"):
            return match[0]
        absolute = urljoin(BASE + relative, target)
        return 'href="' + html.escape(absolute, quote=True) + '" target="_blank" rel="noopener noreferrer"'
    source = re.sub(r'<a\b[^>]*>', lambda m: re.sub(r'href="([^"]+)"', live_link, m[0]), source)
    return source


def build():
    samples = {}
    for key, route, label, note in PAGES:
        samples[key] = {"label": label, "note": note, "en": build_page("en", route),
                        "ja": build_page("ja", route)}
    css = (HERE / "showcase/direction.css").read_text()
    # JSON script payload safely encodes the full page strings without
    # allowing closing script tags to escape the data block.
    payload = json.dumps({"pages": samples, "direction": css}, ensure_ascii=False).replace("<", "\\u003c")
    template = (HERE / "showcase/review-shell.html").read_text()
    assert template.count("__SHOWCASE_JSON__") == 1
    output = template.replace("__SHOWCASE_JSON__", payload)
    out = HERE / "showcase/index.html"
    out.write_text(output)
    print(f"{out.relative_to(ROOT)} · {out.stat().st_size} bytes · sha256 {hashlib.sha256(out.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    build()
