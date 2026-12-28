"""Optional Playwright browser smoke test for the deployed static site.
Run against the preview HTTP server or the existing GitHub Pages prefix.
No browser dependency is added to the website or its existing CI.
"""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("--base", required=True)
parser.add_argument("--chromium")
parser.add_argument("--screenshots", type=Path)
args = parser.parse_args()
base = args.base.rstrip("/") + "/"
if args.screenshots:
    args.screenshots.mkdir(parents=True, exist_ok=True)

routes = ["", "lectures/", *["explorations/" + name + "/" for name in
          ("integer", "floating-point", "stack-frame", "memory-layout", "control-flow", "cache")]]
errors = []
checks = 0
with sync_playwright() as p:
    launch = {"headless": True, "args": ["--disable-gpu", "--disable-dev-shm-usage"]}
    if args.chromium:
        launch["executable_path"] = args.chromium
    browser = p.chromium.launch(**launch)
    for width in (1440, 390, 320):
        for lang in ("en", "ja"):
            page = browser.new_page(viewport={"width": width, "height": 1000})
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("response", lambda r: errors.append(f"{r.status}: {r.url}")
                    if r.status >= 400 and r.url.startswith(base) and "favicon" not in r.url else None)
            for route in routes:
                url = base + ("ja/" if lang == "ja" else "") + route
                page.goto(url, wait_until="networkidle")
                assert page.locator("html").get_attribute("lang") == lang
                assert page.locator(".masthead").evaluate("(e)=>getComputedStyle(e).backgroundColor") == "rgb(153, 0, 0)", url
                assert page.locator("html").evaluate("(e)=>getComputedStyle(e).backgroundColor") == "rgb(255, 255, 255)", url
                if route.startswith("explorations/"):
                    page.locator("#explorer").wait_for(state="visible")
                if route == "lectures/":
                    page.locator("#lecture-search").fill("12")
                    assert page.locator("#lecture-12").is_visible()
                    assert not page.locator("#lecture-01").is_visible()
                    page.locator("#lecture-search").fill("")
                elif route.endswith("integer/"):
                    assert page.locator("#binary").inner_text() == "1001"
                    page.locator('button[data-step="1"]').click()
                    assert page.locator("#binary").inner_text() == "1010"
                elif route.endswith("floating-point/"):
                    page.locator('button[data-pattern="6400"]').click()
                    assert page.locator("#hexadecimal").inner_text().lower().endswith("6400")
                    page.locator("#next").click()
                    assert page.locator("#current-value").inner_text() == "1025"
                    old = page.locator("#view-scale").inner_text()
                    page.locator("#zoom-in").click()
                    assert page.locator("#view-scale").inner_text() != old
                elif route.endswith("memory-layout/"):
                    assert page.locator("#size").inner_text() == "24 B"
                    page.locator("#tighten").click()
                    assert page.locator("#size").inner_text() == "16 B"
                elif route.endswith("stack-frame/"):
                    old = page.locator("#step-count").inner_text()
                    page.locator("#forward").click()
                    assert page.locator("#step-count").inner_text() != old
                    page.locator("#back").click()
                    assert page.locator("#step-count").inner_text() == old
                elif route.endswith("control-flow/"):
                    old = page.locator("#progress").inner_text()
                    page.locator("#forward").click()
                    assert page.locator("#progress").inner_text() != old
                    page.locator("#unsigned").click()
                    assert page.locator("#unsigned").get_attribute("aria-pressed") == "true"
                elif route.endswith("cache/"):
                    old = page.locator("#counter").inner_text()
                    page.locator("#forward").click()
                    assert page.locator("#counter").inner_text() != old
                    page.locator('button[data-pattern="columns"]').click()
                    assert page.locator('button[data-pattern="columns"]').get_attribute("aria-pressed") == "true"
                dims = page.locator("html").evaluate("(e)=>[e.scrollWidth,e.clientWidth]")
                assert dims[0] <= dims[1]+1, (url,width,dims)
                page.keyboard.press("Tab")
                assert page.locator(":focus").count() == 1, url
                if args.screenshots and width in (1440,390):
                    page.screenshot(path=str(args.screenshots / (f"{width}-{lang}-{route.strip('/').replace('/', '-') or 'home'}.png")))
                checks += 1
            page.goto(base + ("ja/" if lang == "ja" else "") + "labs/cache/")
            page.wait_for_url("**/explorations/cache/")
            page.close()
    browser.close()
assert not errors, errors
print(f"PASS {checks} page/edition/viewport combinations; six interactive models, lecture filter, old cache route, layout and focus.")
