"""Build the checked-in Japanese pages from canonical HTML and a plain-text catalog."""
import argparse
import html
from pathlib import Path, PurePosixPath
import posixpath
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
CATALOG = ROOT / "docs/ja-static.tsv"
RICH = ROOT / "docs/ja-rich.tsv"
TOKEN = re.compile(r"<!--.*?-->|<[^>]*>|[^<]+", re.S)
WORD = re.compile(r"[A-Za-z]")
ATTR = re.compile(r'(?P<name>aria-label|placeholder|title|alt|content)="(?P<value>[^"]*)"')
SRC = re.compile(r'(href|src)="([^"]+)"')
SWITCH = re.compile(r'<span class="languages"[^>]*>.*?</a></span>',re.S)
ALTERNATES = re.compile(r"  <!-- LOCALIZED EDITIONS -->.*?  <!-- /LOCALIZED EDITIONS -->\n",re.S)
EXEMPT = re.compile(r"^(?:CSAPP Explorer|0x[0-9A-Fa-f]+|A\[r\]\[c\]|[A-Z][0-9]+|[A-Z]|[0-9]+|[A-Z_]+|ret|movq|call|add_one|cache|rsp|rbp|rax|edi|eax|SF|ZF|CF|OF|NaN|Infinity|TMin|TMax|UMax|L[0-9]+)$")
PUBLIC_BASE = "https://druidream.github.io/csapp-explorer/"
RAW_TAGS = {"pre","code","script","style"}


def canonical_paths():
    return sorted(p for p in SITE.rglob("*.html") if "ja" not in p.relative_to(SITE).parts)


def relative(from_file,to):
    return posixpath.relpath(str(to),str(from_file.parent))


def switch(page,language):
    if language=="en":
        href=relative(page, PurePosixPath("ja")/page.parent)+"/"
        return f'<span class="languages" role="group" aria-label="Language"><span aria-current="true" lang="en">EN</span><span aria-hidden="true">/</span><a lang="ja" hreflang="ja" href="{href}">日本語</a></span>'
    href=relative(PurePosixPath("ja")/page,page.parent)+"/"
    return f'<span class="languages" role="group" aria-label="言語"><a lang="en" hreflang="en" href="{href}">EN</a><span aria-hidden="true">/</span><span aria-current="true" lang="ja">日本語</span></span>'


def alternate_links(page,language):
    source=page if language=="en" else PurePosixPath("ja")/page
    en=relative(source,page.parent)+"/"
    ja=relative(source,PurePosixPath("ja")/page.parent)+"/"
    suffix = "" if source.parent == PurePosixPath(".") else str(source.parent) + "/"
    canonical = PUBLIC_BASE + suffix
    return ("  <!-- LOCALIZED EDITIONS -->\n"
            + f'  <link rel="canonical" href="{canonical}">\n'
            + '  <meta property="og:site_name" content="CSAPP Explorer">\n'
            + f'  <meta property="og:url" content="{canonical}">\n'
            + f'  <meta property="og:locale" content="{"en_US" if language=="en" else "ja_JP"}">\n'
            + "".join(f'  <link rel="alternate" hreflang="{code}" href="{url}">\n'
                      for code,url in [("en",en),("ja",ja),("x-default",en)])
            + "  <!-- /LOCALIZED EDITIONS -->\n")


def with_alternates(text,page,language):
    if 'http-equiv="refresh"' in text:
        return text
    title = re.search(r"<title>([^<]+)</title>", text)[1]
    metadata = alternate_links(page,language).replace(
        "  <!-- /LOCALIZED EDITIONS -->",
        f'  <meta property="og:title" content="{html.escape(html.unescape(title), quote=True)}">\n'
        "  <!-- /LOCALIZED EDITIONS -->",
    )
    return ALTERNATES.sub("",text).replace("</head>",metadata+"</head>",1)


def english_nav(path,text):
    p=PurePosixPath(path.relative_to(SITE).as_posix())
    if 'http-equiv="refresh"' in text:
        return text
    nav=switch(p,"en")
    if SWITCH.search(text):
        return with_alternates(SWITCH.sub(nav,text,count=1),p,"en")
    text,n=re.subn(r'<a href="[^"]+"(?: aria-current="page")?>Cache Explorer</a>',nav,text,count=1)
    if n!=1:
        raise ValueError("Cache link or language switch missing: "+str(p))
    return with_alternates(text,p,"en")


def dictionary(catalog=CATALOG):
    if not catalog.exists(): return {}
    rows={}
    for line in catalog.read_text(encoding="utf8").splitlines():
        if not line.strip() or line.startswith("#"): continue
        en,ja=line.split("\t",1)
        if en in rows: raise ValueError("Duplicate translation: "+en)
        rows[en]=ja if ja else en
    return rows


def key(text):
    return " ".join(html.unescape(text).split())


def localize(path, text, translations, missing=None):
    page=PurePosixPath(path.relative_to(SITE).as_posix())
    text=ALTERNATES.sub("",SWITCH.sub("<!-- LANG_SWITCH -->",text,count=1))
    rich = {}
    for i,(en,ja) in enumerate(dictionary(RICH).items()):
        en = en.replace("\\n","\n")
        if en in text:
            assert sorted(re.findall(r"<code>(.*?)</code>",en)) == sorted(re.findall(r"<code>(.*?)</code>",ja))
            marker=f"<!-- JA_RICH_{i} -->"
            rich[marker]=ja
            text=text.replace(en,marker)
    tokenized=TOKEN.findall(text)
    out=[]
    raw=[]
    def translate(value):
        k=key(value)
        if not k or not WORD.search(k) or EXEMPT.fullmatch(k): return value
        if k not in translations:
            if missing is None: raise ValueError(str(page)+": missing Japanese copy: "+k)
            missing.add(k)
            return value
        return html.escape(translations[k],quote=False)
    for token in tokenized:
        if token=="<!-- LANG_SWITCH -->": out.append(switch(page,"ja"));continue
        if token.startswith("<!--"): out.append(rich.get(token,token));continue
        if token.startswith("<"):
            m=re.match(r"<(/?)([a-zA-Z]+)(?:[\s>/])",token)
            if m and m[2].lower() in RAW_TAGS:
                if not m[1]: raw.append(m[2].lower())
                elif raw and raw[-1]==m[2].lower(): raw.pop()
            def attr(a):
                name,src=a["name"],a["value"]
                if name=="content" and 'name="description"' not in token:
                    return a[0]
                return name+'="'+html.escape(html.unescape(translate(src)),quote=True)+'"'
            token=ATTR.sub(attr,token)
            if token.startswith("<html"): token=token.replace('lang="en"','lang="ja"')
            def link(a):
                name,uri=a.groups()
                address=uri.split("#",1)[0].split("?",1)[0]
                if not re.search(r"\.(css|js|svg|png)$",address) or ":" in address:
                    return a[0]
                dest=posixpath.normpath(posixpath.join(str(page.parent),uri))
                return f'{name}="{relative(PurePosixPath("ja")/page, PurePosixPath(dest))}"'
            out.append(SRC.sub(link,token))
        elif not raw:
            m=re.fullmatch(r"(\s*)(.*?)(\s*)",token,re.S)
            out.append(m[1]+translate(m[2])+m[3])
        else: out.append(token)
    return with_alternates("".join(out),page,"ja")


def run(write=False, list_missing=False):
    miss=set(); translations=dictionary()
    for p in canonical_paths():
        source=p.read_text(encoding="utf8")
        en=english_nav(p,source)
        dest=SITE/"ja"/p.relative_to(SITE)
        ja=localize(p,en,translations,miss if list_missing else None)
        if list_missing: continue
        for f,content in [(p,en),(dest,ja)]:
            if write:
                f.parent.mkdir(parents=True,exist_ok=True)
                f.write_text(content,encoding="utf8")
            elif not f.exists() or f.read_text(encoding="utf8")!=content:
                raise ValueError("Regenerate "+str(f.relative_to(ROOT)))
    return miss

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--write",action="store_true")
    p.add_argument("--missing",action="store_true")
    args=p.parse_args()
    for value in sorted(run(args.write,args.missing)):
        print(value)
