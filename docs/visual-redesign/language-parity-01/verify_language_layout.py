"""Measure explicit language-dependent design properties without changing content.

Use --audit to report historical differences rather than assert parity.
The language attribute is toggled on the already-rendered DOM, so translations
and their intrinsic length cannot be mistaken for design-system differences.
"""
import argparse
import json
from collections import defaultdict
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("--base", required=True)
parser.add_argument("--chromium")
parser.add_argument("--audit", action="store_true")
args = parser.parse_args()
base = args.base.rstrip("/") + "/"
routes = ["", "lectures/"] + [
    f"explorations/{name}/" for name in
    ("integer", "floating-point", "stack-frame", "memory-layout", "control-flow", "cache")
]
groups = {
    "global font stack": ["body,.wordmark,.nav a,code,pre", ["fontFamily"]],
    "global case transform": [".label,.figure-id,.badge,.number,.topic", ["textTransform"]],
    "heading line-height/tracking": ["h1,h2", ["lineHeight","letterSpacing"]],
    "home title size": [".hero h1", ["fontSize"]],
    "diagram font role": [".diagram text,.flow-figure text", ["fontFamily"]],
    "home diagram small labels": [".diagram .small", ["fontSize"]],
    "control-flow node labels": [".flow-figure g[data-block] text", ["fontSize"]],
    "control-flow edge labels": [".flow-figure .edge-label", ["fontSize"]],
    "memory table header wrap": [".members thead th", ["overflowWrap"]],
    "stack step marker wrap": [".asm-next", ["whiteSpace"]],
}
props = ["fontFamily","fontSize","fontWeight","lineHeight","letterSpacing","textTransform",
         "whiteSpace","overflowWrap","wordBreak","display","flexDirection","flexWrap",
         "alignItems","justifyContent","columnGap","rowGap","paddingTop","paddingRight",
         "paddingBottom","paddingLeft","marginTop","marginRight","marginBottom","marginLeft",
         "minWidth","minHeight","maxWidth","maxHeight","boxSizing","textAlign"]
# Do not compare CSS used heights or widths of content-sized boxes: glyphs and
# intrinsic text wrapping can vary with translation without a layout rule change.
toggle = """({groups,props}) => {
 const root=document.documentElement,original=root.lang;
 const nodes=[...document.body.querySelectorAll('*')];
 const choose=Object.fromEntries(Object.entries(groups).map(([k,[selector,p]])=>[k,[...document.querySelectorAll(selector)].map(e=>[e,p])]));
 function capture(){
  const all=nodes.map(e=>props.map(p=>getComputedStyle(e)[p]));
  return {all,groups:Object.fromEntries(Object.entries(choose).map(([k,els])=>[k,els.map(([e,p])=>p.map(prop=>getComputedStyle(e)[prop]))]))};
 }
 root.lang='en'; const en=capture(); root.lang='ja'; const ja=capture(); root.lang=original;
 const changed={};
 for(const [k,values] of Object.entries(en.groups)){
  const index=values.findIndex((v,i)=>JSON.stringify(v)!==JSON.stringify(ja.groups[k][i]));
  if(index>=0)changed[k]={en:values[index],ja:ja.groups[k][index]};
 }
 const differences={};
 en.all.forEach((row,i)=>row.forEach((v,j)=>{if(v!==ja.all[i][j])differences[props[j]]=(differences[props[j]]||0)+1;}));
 return {changed,differences};
}"""
pair = """() => {
 const sample = e => {const s=getComputedStyle(e),r=e.getBoundingClientRect();return {
  fontFamily:s.fontFamily,fontSize:s.fontSize,fontWeight:s.fontWeight,lineHeight:s.lineHeight,
  letterSpacing:s.letterSpacing,width:Math.round(r.width*100)/100,height:Math.round(r.height*100)/100
 }};
 const selectors=['.wordmark','.wordmark span','.masthead','.nav','.nav > a:nth-child(1)',
  '.nav > a:nth-child(2)','.languages','h1','h2'];
 const out=Object.fromEntries(selectors.filter(s=>document.querySelector(s)).map(s=>[s,sample(document.querySelector(s))]));
 out.svgText=[...document.querySelectorAll('.diagram text')].map(e=>[e.getAttribute('x'),e.getAttribute('y'),e.getAttribute('font-size'),e.getAttribute('class')]);
 out.overflow=document.documentElement.scrollWidth>document.documentElement.clientWidth+1;
 return out;
}"""
found=defaultdict(set); examples={}; property_counts=defaultdict(int)
pairs=[]; errors=[]; case_count=0
with sync_playwright() as p:
    launch={"headless":True,"args":["--disable-gpu","--disable-dev-shm-usage"]}
    if args.chromium: launch["executable_path"]=args.chromium
    browser=p.chromium.launch(**launch)
    for width in (1440,390,320):
        page=browser.new_page(viewport={"width":width,"height":1000})
        page.on("pageerror",lambda e:errors.append(str(e)))
        for route in routes:
            actual={}
            for language in ("en","ja"):
                url=base+("ja/" if language=="ja" else "")+route
                page.goto(url,wait_until="domcontentloaded")
                if route.startswith("explorations/"):
                    page.locator("#explorer").wait_for(state="visible")
                result=page.evaluate(toggle,{"groups":groups,"props":props})
                actual[language]=page.evaluate(pair)
                if actual[language]["overflow"]:
                    errors.append(f"Horizontal overflow: {width} {language} {route}")
                for group,example in result["changed"].items():
                    found[group].add(route or "home")
                    examples.setdefault(group,{**example,"route":route or "home","width":width})
                for prop,count in result["differences"].items(): property_counts[prop]+=count
                if not args.audit and result["differences"]:
                    errors.append(f"Language toggle changed CSS: {width} {language} {route} {result['differences']}")
                case_count+=1
            en,ja=actual["en"],actual["ja"]
            if en["svgText"]!=ja["svgText"]:
                found["home SVG geometry"].add(route or "home")
                examples.setdefault("home SVG geometry",{"en":en["svgText"],"ja":ja["svgText"]})
                if not args.audit: errors.append("Localized SVG text geometry differs")
            for selector in (".wordmark",".wordmark span","h1","h2"):
                if selector in en and selector in ja:
                    for prop in ("fontFamily","fontSize","fontWeight","lineHeight","letterSpacing"):
                        if not args.audit and en[selector][prop]!=ja[selector][prop]:
                            errors.append(f"Pair mismatch: {width} {route} {selector} {prop}")
            if not args.audit:
                # Stable global navigation slots across actual translations.
                for selector in (".masthead",".nav",".nav > a:nth-child(1)",".nav > a:nth-child(2)",".languages"):
                    if abs(en[selector]["width"]-ja[selector]["width"])>0.5 or abs(en[selector]["height"]-ja[selector]["height"])>0.5:
                        errors.append(f"Navigation box mismatch: {width} {route} {selector}")
            if width==1440 and route=="":
                pairs.append({"width":width,"home_header":{k:{"en":en[k],"ja":ja[k]} for k in (".wordmark","h1","h2",".nav")}})
        page.close()
    browser.close()
print(json.dumps({"cases":case_count,"groups":{k:sorted(v) for k,v in found.items()},
    "examples":examples,"changed_properties":dict(property_counts),"actual_pairs":pairs,"errors":errors},ensure_ascii=False,indent=2))
if errors: raise SystemExit(1)
