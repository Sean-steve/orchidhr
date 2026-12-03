"""Ensure original logo bytes and recovered media are locally served."""
import hashlib,json
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/"dist"
expected="344921692eda0debc79401b1a086033018e88a582ca21db6fc67dbb762ec4e1a"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ROOT/"public/brand/orchidhr-logo.webp")==expected
assert sha(DIST/"brand/orchidhr-logo.webp")==expected
for f in DIST.rglob("*.html"):
    html=f.read_text(encoding="utf-8")
    assert "brand/orchidhr-logo.webp" in html,f
    assert "brand/orchidhr-logo.png" not in html,f
manifest=ROOT/"content/media-manifest.json"
if manifest.exists():
    data=json.loads(manifest.read_text())
    home=(DIST/"index.html").read_text(encoding="utf-8")
    assert "client-logo-grid" in home
    for item in data["clients"]+data["photos"]:
        assert sha(DIST/item["path"])==item["sha256"],item["path"]
        if item["role"]=="client":assert item["path"] in home,item["path"]
    assert "https://orchidhr.co.ke/wp-content/uploads/" not in home
    print("PASS: exact original logo, local client showcase and photo hashes.",len(data["clients"]),len(data["photos"]))
else:
    print("PASS: exact owner-uploaded logo. Media recovery still pending.")
