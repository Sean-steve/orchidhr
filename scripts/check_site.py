from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
root=Path(__file__).resolve().parents[1]
dist=root/"dist"
class Audit(HTMLParser):
    def __init__(self): super().__init__(); self.urls=[]; self.h1=0; self.noindex=False; self.ids=set(); self.logo=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="h1": self.h1+=1
        if a.get("id"): self.ids.add(a["id"])
        if tag=="meta" and a.get("name")=="robots": self.noindex="noindex" in a.get("content","")
        if tag=="img" and "logo" in a.get("class",""): self.logo=bool(a.get("alt"))
        for key in ("href","src"):
            if key in a: self.urls.append(a[key])
pages=list(dist.rglob("index.html"))
assert len(pages)==31, f"Expected 31 pages, got {len(pages)}"
errors=[]
for f in pages:
    a=Audit(); a.feed(f.read_text(encoding="utf-8"))
    if a.h1!=1 or not a.noindex or not a.logo: errors.append(f"{f}: missing h1, logo or noindex")
    for url in a.urls:
        u=urlsplit(url)
        if u.scheme or u.netloc: continue
        if not u.path:
            if u.fragment and u.fragment not in a.ids: errors.append(f"{f}: invalid anchor {url}")
            continue
        target=(f.parent/unquote(u.path)).resolve()
        if target.is_dir(): target=target/"index.html"
        if not target.is_relative_to(dist.resolve()) or not target.is_file(): errors.append(f"{f}: broken local link {url}")
for s in json.loads((root/"content/source-inventory.json").read_text())["services"]:
    assert (dist/s["legacyPath"].strip("/")/"index.html").is_file(),s["legacyPath"]
assert (dist/"robots.txt").read_text()=="User-agent: *\nDisallow: /\n"
assert not errors,"\n".join(errors)
print(f"PASS: {len(pages)} pages, local navigation, service routes, logo alt text and staging indexing restrictions.")
