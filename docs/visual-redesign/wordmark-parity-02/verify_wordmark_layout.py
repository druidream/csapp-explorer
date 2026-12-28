"""Pixel-level brand parity and locale-independent style checks.
Requires Playwright and Pillow for QA only, not for the website.
"""
import argparse
import hashlib
import io
import json
from collections import Counter
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("--base", required=True)
parser.add_argument("--engine", choices=("chromium", "webkit"), default="chromium")
parser.add_argument("--executable")
args = parser.parse_args()
BASE = args.base.rstrip("/") + "/"
ROUTES = ["", "lectures/"] + [
    f"explorations/{name}/" for name in
    ("integer", "floating-point", "stack-frame", "memory-layout", "control-flow", "cache")
]
PROPS = [
    "fontFamily", "fontSize", "fontWeight", "fontStyle", "fontStretch",
    "lineHeight", "letterSpacing", "textTransform", "whiteSpace", "overflowWrap", "wordBreak",
    "display", "position", "flexDirection", "flexWrap", "justifyContent", "alignItems",
    "columnGap", "rowGap", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft",
    "marginTop", "marginRight", "marginBottom", "marginLeft", "boxSizing", "textAlign",
    "color", "backgroundColor", "borderTopColor", "borderRightColor", "borderBottomColor",
    "borderLeftColor", "outlineColor", "fill", "stroke", "opacity", "visibility", "backgroundImage"
]
# Used dimensions (paragraph height/width, auto grid track sizes) are not font
# or layout declarations: translations may naturally wrap. Fixed chrome boxes
# are compared separately as actual browser rectangles.
MEASURE = """props => {
 const root=document.documentElement, original=root.lang;
 const all=[...document.body.querySelectorAll('*')];
 const capture=()=>all.map(e=>{const cs=getComputedStyle(e);return props.map(p=>cs[p])});
 root.lang='en'; const en=capture(); root.lang='ja'; const ja=capture(); root.lang=original;
 const diff={};
 for (let i=0;i<en.length;i++) for(let j=0;j<props.length;j++)
   if(en[i][j]!==ja[i][j]) diff[props[j]]=(diff[props[j]]||0)+1;
 const img=document.querySelector('.wordmark-image');
 const rect=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
 const groups={};
 for(const e of document.querySelectorAll('main *')){
   if (!e.id && !e.getAttribute('class')) continue;
   const key=[e.tagName,e.id,e.getAttribute('class')||''].join('|');
   const cs=getComputedStyle(e);
   (groups[key]??=[]).push(props.map(p=>cs[p]));
 }
 return {diff,groups,image:{url:img.currentSrc,ready:img.complete&&img.naturalWidth>0,
  lang:img.lang,rect:rect(img),alt:img.alt},chrome:
 ['.masthead','.wordmark','.nav','.nav > a:nth-child(1)','.nav > a:nth-child(2)','.languages'].map(s=>rect(document.querySelector(s))),
 overflow:root.scrollWidth>root.clientWidth+1};
}"""

def drive(page, route):
    if route.endswith("integer/"):
        page.locator('button[data-step="1"]').click()
        assert page.locator("#binary").inner_text() == "1010"
    elif route.endswith("floating-point/"):
        page.locator('button[data-pattern="6400"]').click()
        page.locator("#next").click()
        assert page.locator("#current-value").inner_text() == "1025"
    elif route.endswith("stack-frame/") or route.endswith("control-flow/") or route.endswith("cache/"):
        page.locator("#forward").click()
    elif route.endswith("memory-layout/"):
        page.locator("#tighten").click()
        assert page.locator("#size").inner_text() == "16 B"

def compare_groups(en, ja, errors, context):
    if en.keys() != ja.keys():
        errors.append({"at":context,"missing_group_keys":sorted(en.keys()^ja.keys())})
    for key in en.keys() & ja.keys():
        if len(en[key])!=len(ja[key]):
            errors.append({"at":context,"group":key,"count":[len(en[key]),len(ja[key])]})
            continue
        # Some content is reordered in a localized sentence while its semantic
        # role stays fixed. Compare multisets for elements with the same role.
        if Counter(map(tuple,en[key]))!=Counter(map(tuple,ja[key])):
            mismatches = sorted({PROPS[i] for a,b in zip(en[key],ja[key])
                                 for i in range(len(PROPS)) if a[i]!=b[i]})
            errors.append({"at":context,"group":key,"properties":mismatches})

errors=[]; samples=[]; checks=0; state_checks=0; common_asset=None
with sync_playwright() as p:
    launch={"headless":True}
    if args.executable:
        launch["executable_path"]=args.executable
    if args.engine=="chromium": launch["args"]=["--disable-gpu","--disable-dev-shm-usage"]
    browser=getattr(p,args.engine).launch(**launch)
    for width in (1440,390,320):
        contexts={lang:browser.new_context(viewport={"width":width,"height":1000},
              device_scale_factor=1,locale=locale)
              for lang,locale in [("en","en-US"),("ja","ja-JP")]}
        pages={lang:context.new_page() for lang,context in contexts.items()}
        for page in pages.values():
            page.on("pageerror",lambda e:errors.append({"pageerror":str(e)}))
        for route in ROUTES:
            observed={}; states={}; pictures={}
            ctx=f"{width}:{route or 'home'}"
            for language,page in pages.items():
                page.goto(BASE+("ja/" if language=="ja" else "")+route,wait_until="domcontentloaded")
                assert page.locator("html").get_attribute("lang")==language
                if route.startswith("explorations/"):page.locator("#explorer").wait_for(state="visible")
                page.locator(".wordmark-image").evaluate("(img)=>img.decode()")
                page.evaluate("document.fonts.ready")
                data=page.evaluate(MEASURE,PROPS)
                if data["diff"] or data["overflow"] or not data["image"]["ready"]:
                    errors.append({"at":ctx+":"+language,"diff":data["diff"],"overflow":data["overflow"],"image":data["image"]})
                if data["image"]["alt"]!="CSAPP Explorer" or data["image"]["lang"]!="en":
                    errors.append({"at":ctx+":"+language,"wrong_image_identity":data["image"]})
                if common_asset is None: common_asset=data["image"]["url"]
                if data["image"]["url"]!=common_asset:
                    errors.append({"at":ctx+":"+language,"different_asset":data["image"]["url"]})
                observed[language]=data
                pictures[language]=Image.open(io.BytesIO(page.locator(".wordmark-image").screenshot())).convert("RGB")
                checks+=1
                if route.startswith("explorations/"):
                    drive(page,route)
                    changed=page.evaluate(MEASURE,PROPS)
                    if changed["diff"] or changed["overflow"]:
                        errors.append({"at":ctx+":"+language+":interacted","diff":changed["diff"],"overflow":changed["overflow"]})
                    states[language]=changed
                    state_checks+=1
            en,ja=observed["en"],observed["ja"]
            if pictures["en"].size!=pictures["ja"].size or ImageChops.difference(pictures["en"],pictures["ja"]).getbbox():
                errors.append({"at":ctx,"wordmark_pixel_mismatch":True})
            for before,after in zip(en["chrome"],ja["chrome"]):
                if any(abs(a-b)>.5 for a,b in zip(before,after)):
                    errors.append({"at":ctx,"fixed_chrome_mismatch":[before,after]})
            compare_groups(en["groups"],ja["groups"],errors,ctx)
            if states: compare_groups(states["en"]["groups"],states["ja"]["groups"],errors,ctx+":interacted")
            if route=="":
                samples.append({"width":width,"wordmark_rect":en["image"]["rect"],
                    "size":pictures["en"].size,
                    "pixel_sha256":hashlib.sha256(pictures["en"].tobytes()).hexdigest()})
        for context in contexts.values(): context.close()
    version=browser.version
    browser.close()
print(json.dumps({"engine":args.engine,"version":version,"page_combinations":checks,
    "interacted_states":state_checks,"checked_style_properties":len(PROPS),"home_samples":samples,
    "errors":errors},ensure_ascii=False,indent=2))
if errors: raise SystemExit(1)
