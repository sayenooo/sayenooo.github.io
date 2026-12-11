"""Check static portfolio pages, local links, metadata, images and JS syntax."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import subprocess, tempfile, sys, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
BASE="https://sayenooo.github.io/"
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path=path
        self.ids=[]; self.refs=[]; self.h1=0; self.errors=[]; self.description=False; self.canonical=None; self.title=False; self.scripts=[]; self.in_script=False; self.buf=[]
        self.language=False; self.viewport=False; self.controls=[]; self.skip_links=0
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get("id"): self.ids.append(a["id"])
        if tag=="html" and a.get("lang"): self.language=True
        if tag=="meta" and a.get("name")=="viewport": self.viewport=True
        if a.get("aria-controls"): self.controls.extend(a["aria-controls"].split())
        if tag=="a" and "skip" in a.get("class","").split() and a.get("href","").startswith("#"): self.skip_links+=1
        if tag=="a" and a.get("target")=="_blank" and "noopener" not in a.get("rel","").split(): self.errors.append("external link lacks noopener")
        if tag=="h1": self.h1+=1
        if tag=="title": self.title=True
        if tag=="meta" and a.get("name")=="description" and a.get("content"): self.description=True
        if tag=="link" and a.get("rel")=="canonical": self.canonical=a.get("href")
        if tag=="img" and not a.get("alt"): self.errors.append("image missing alt")
        if tag=="script" and not a.get("src") and a.get("type","") in ("","text/javascript","application/javascript"):
            self.in_script=True; self.buf=[]
        for key in ("href","src","poster"):
            if a.get(key): self.refs.append(a[key])
    def handle_data(self, data):
        if self.in_script: self.buf.append(data)
    def handle_endtag(self, tag):
        if tag=="script" and self.in_script:
            self.scripts.append("".join(self.buf)); self.in_script=False
pages={p:Page(p) for p in ROOT.rglob("index.html") if ".git" not in p.parts and "node_modules" not in p.parts}
errors=[]; refs=0
for p,page in pages.items():
    rel=p.relative_to(ROOT).as_posix()
    expected=BASE if rel=="dream/index.html" else BASE+rel.removesuffix("index.html")
    if rel=="dream/index.html" and p.read_bytes()!=(ROOT/"index.html").read_bytes(): errors.append("Dream alias differs from primary homepage")
    if page.h1!=1 or not page.title or not page.description or page.canonical!=expected: errors.append(f"{rel}: metadata or h1")
    if not page.language or not page.viewport or not page.skip_links: errors.append(f"{rel}: missing language, viewport or skip link")
    for control in page.controls:
        if control not in page.ids: errors.append(f"{rel}: aria-controls target missing: {control}")
    for k,n in Counter(page.ids).items():
        if n>1: errors.append(f"{rel}: duplicate id {k}")
    errors.extend(f"{rel}: {e}" for e in page.errors)
    for u in page.refs:
        try: parsed=urlsplit(u)
        except ValueError: errors.append(f"{rel}: malformed URL"); continue
        if parsed.scheme or parsed.netloc: continue
        if not parsed.path: target=p
        elif parsed.path.startswith("/"): target=(ROOT/unquote(parsed.path.lstrip("/"))).resolve()
        else: target=(p.parent/unquote(parsed.path)).resolve()
        if target.is_dir(): target=target/"index.html"
        refs+=1
        if not target.is_relative_to(ROOT) or not target.is_file(): errors.append(f"{rel}: missing {u}")
        elif parsed.fragment and target in pages and unquote(parsed.fragment) not in pages[target].ids: errors.append(f"{rel}: missing fragment {u}")
    for i,script in enumerate(page.scripts):
        with tempfile.NamedTemporaryFile(mode="w",suffix=".js",encoding="utf-8") as f:
            f.write(script); f.flush()
            result=subprocess.run(["node","--check",f.name],capture_output=True,text=True)
            if result.returncode: errors.append(f"{rel}: inline JS {i+1}: {result.stderr}")
for p in (ROOT/"assets").glob("*.js"):
    result=subprocess.run(["node","--check",str(p)],capture_output=True,text=True)
    if result.returncode: errors.append(result.stderr)
# Approved V4 visual baseline. Change only after explicit design approval.
import hashlib, json, re
lock=json.loads((ROOT/"scripts/approved_design.json").read_text(encoding="utf-8"))
patterns={"style":r"<style>[\s\S]*?</style>","hero":r'<header class="hero"[\s\S]*?</header>',"nav":r'<nav class="nav"[\s\S]*?</nav>'}
for route in ("index.html","dream/index.html"):
    html=(ROOT/route).read_text(encoding="utf-8")
    for part,pattern in patterns.items():
        match=re.search(pattern,html)
        if not match:
            errors.append(f"{route}: approved {part} missing")
            continue
        data=match.group(0).encode("utf-8")
        digest=hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
        if digest!=lock["git_blob_sha1"][part]:
            errors.append(f"{route}: approved {part} changed; design approval required")
    sections=re.findall(r'<section[^>]*id="([^"]+)"',html)
    if sections!=lock["sections"]:
        errors.append(f"{route}: approved section order changed; design approval required")

ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
locs={x.text for x in ET.parse(ROOT/"sitemap.xml").findall("s:url/s:loc",ns)}
if locs!={p.canonical for p in pages.values()}: errors.append("sitemap and index pages differ")
print(f"Checked {len(pages)} pages and {refs} local references; {len(errors)} issues.")
for e in errors: print(e)
sys.exit(bool(errors))
