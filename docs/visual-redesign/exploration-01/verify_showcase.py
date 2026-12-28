"""Optional browser QA for the review artifact; no product/browser dependency."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGES = {"home": ".hero", "integer": "#bits .bit-button", "stack": "#listing .asm-line", "memory": "#byte-maps .byte-cell"}
parser = argparse.ArgumentParser()
parser.add_argument("--chromium", help="Use an installed Chromium executable")
parser.add_argument("--screenshots", type=Path)
args = parser.parse_args()
if args.screenshots:
    args.screenshots.mkdir(parents=True, exist_ok=True)


def check_bounds(page, frame, context):
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), ("shell horizontal overflow", context)
    dims = frame.locator("html").evaluate("(e)=>[e.scrollWidth, e.clientWidth]")
    assert dims[0] <= dims[1] + 1, ("specimen horizontal overflow", context, dims)


def check_state(frame, key):
    if key == "integer":
        assert frame.locator("#binary").inner_text() == "1001"
        frame.locator('button[data-step="1"]').click()
        assert frame.locator("#binary").inner_text() == "1010"
        return "#binary", "1010"
    if key == "stack":
        frame.locator("#forward").click()
        assert "1" in frame.locator("#step-count").inner_text()
        frame.locator("#forward").click()
        return "#step-count", frame.locator("#step-count").inner_text()
    if key == "memory":
        assert frame.locator("#size").inner_text() == "24 B"
        frame.locator("#tighten").click()
        assert frame.locator("#size").inner_text() == "16 B"
        return "#size", "16 B"
    return None, None


with sync_playwright() as p:
    launch = {"headless": True, "args": ["--disable-gpu", "--disable-dev-shm-usage"]}
    if args.chromium:
        launch["executable_path"] = args.chromium
    browser = p.chromium.launch(**launch)
    errors = []
    checks = 0
    for width in [1440, 390, 320]:
        for lang in ["en", "ja"]:
            page = browser.new_page(viewport={"width": width, "height": 1040 if width == 1440 else 900})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto((HERE / "showcase/index.html").as_uri())
            frame = page.frame_locator("#sample")
            page.locator('[data-lang="'+lang+'"]').click()
            for key, marker in PAGES.items():
                page.locator('[data-page="'+key+'"]').click()
                frame.locator(marker).first.wait_for()
                assert frame.locator("html").get_attribute("lang") == lang
                assert frame.locator(".masthead").evaluate("(e)=>getComputedStyle(e).backgroundColor") == "rgb(153, 0, 0)"
                check_bounds(page, frame, (width, lang, key, "proposed"))
                selector, value = check_state(frame, key)
                if args.screenshots and (width in (1440,390)):
                    page.screenshot(path=str(args.screenshots / f"{width}-{lang}-{key}-proposed.png"))
                page.locator('[data-mode="baseline"]').click()
                assert frame.locator("#review-direction").count() == 0
                if selector:
                    assert frame.locator(selector).inner_text() == value
                check_bounds(page, frame, (width, lang, key, "baseline"))
                page.locator('[data-mode="proposed"]').click()
                assert frame.locator("#review-direction").count() == 1
                if selector:
                    assert frame.locator(selector).inner_text() == value
                if key == "stack":
                    frame.locator("#back").click()
                    assert "1" in frame.locator("#step-count").inner_text()
                checks += 1
            if width == 1440:
                page.locator('[data-width="phone"]').click()
                assert frame.locator("html").evaluate("(e)=>e.clientWidth") <= 390
                check_bounds(page, frame, (width, lang, "phone preview"))
                assert frame.locator("#size").inner_text() == "16 B"
                page.locator('[data-width="desktop"]').click()
                assert frame.locator("html").evaluate("(e)=>e.clientWidth") > 390
            page.close()
    browser.close()
assert not errors, errors
print(f"PASS {checks} specimen/edition/viewport combinations; both visual modes, real controls and state retention.")
