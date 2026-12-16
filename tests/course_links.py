"""Render or audit static links from docs/explorations.json using the standard library."""
import argparse
from html import escape, unescape
import json
from pathlib import Path
import re

ROW = re.compile(
    r'(?P<open><li class="lecture"(?: id="lecture-[0-9]+")? data-lecture="(?P<number>[0-9]+)"[^>]*>)'
    r'(?P<body>.*?)</li>', re.S,
)
RELATED = re.compile(r"<!-- RELATED-LECTURES:START -->.*?<!-- RELATED-LECTURES:END -->", re.S)
REVERSE = re.compile(r'\n[ \t]*<!-- EXPLORATIONS:START -->.*?<!-- EXPLORATIONS:END -->', re.S)


def reverse_links(catalog, titles):
    by_lecture = {n: [] for n in titles}
    for slug, info in catalog.items():
        if not re.fullmatch(r"[a-z][a-z0-9-]*", slug) or not info["title"].strip():
            raise ValueError("Invalid Exploration ID or title")
        numbers = info["lectures"]
        if len(numbers) != len(set(numbers)):
            raise ValueError(f"Duplicate lecture in {slug}")
        for n in numbers:
            if type(n) is not int or n not in titles:
                raise ValueError(f"Unknown lecture for {slug}: {n}")
            by_lecture[n].append((slug, info["title"]))
    return by_lecture


def rendered(root):
    p = root / "site/lectures/index.html"
    original = p.read_text(encoding="utf-8")
    rows = list(ROW.finditer(original))
    titles = {
        int(row["number"]): unescape(re.search(r'<h2 class="lecture-name">([^<]+)</h2>', row["body"])[1])
        for row in rows
    }
    if list(titles) != list(range(1, len(rows) + 1)) or not rows:
        raise ValueError("Lecture anchors require a stable ordered index")
    catalog = json.loads((root / "docs/explorations.json").read_text(encoding="utf-8"))
    by_lecture = reverse_links(catalog, titles)

    def lecture_row(row):
        n = int(row["number"])
        start = re.sub(r' id="lecture-[0-9]+"', "", row["open"]).replace(
            'class="lecture"', f'class="lecture" id="lecture-{n:02d}"'
        )
        body = REVERSE.sub("", row["body"]).rstrip()
        if by_lecture[n]:
            links = "\n".join(
                f'          <a href="../explorations/{slug}/">{escape(title)}</a>'
                for slug, title in by_lecture[n]
            )
            body += ('\n        <!-- EXPLORATIONS:START -->\n'
                     '        <div class="exploration-links" role="group" aria-label="Related explorations">\n'
                     + links + '\n        </div>\n        <!-- EXPLORATIONS:END -->')
        return start + body + "\n      </li>"

    pages = {p: ROW.sub(lecture_row, original)}
    for slug, info in catalog.items():
        page = root / "site/explorations" / slug / "index.html"
        links = "\n".join(
            f'        <li><a href="../../lectures/#lecture-{n:02d}">L{n:02d} · {escape(titles[n])}</a></li>'
            for n in sorted(info["lectures"])
        )
        section = ('<!-- RELATED-LECTURES:START -->\n'
                   '    <nav class="related-lectures" aria-label="Related lectures">\n'
                   '      <h2>Related Lectures</h2>\n      <ul>\n'
                   + links + '\n      </ul>\n    </nav>\n    <!-- RELATED-LECTURES:END -->')
        replaced, count = RELATED.subn(lambda _: section, page.read_text(encoding="utf-8"))
        if count != 1:
            raise ValueError(f"Expected one Related Lectures marker in {slug}")
        pages[page] = replaced
    return pages


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Regenerate checked-in HTML")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    stale = []
    for path, html in rendered(root).items():
        if html != path.read_text(encoding="utf-8"):
            if args.write:
                path.write_text(html, encoding="utf-8")
            else:
                stale.append(str(path.relative_to(root)))
    if stale:
        raise SystemExit("Regenerate stale course links: " + ", ".join(stale))
