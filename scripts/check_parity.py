"""Check reviewed routes and public parity; fail closed for production release."""
import argparse,json
from pathlib import Path
from urllib.parse import urlsplit
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/"dist"
p=argparse.ArgumentParser()
p.add_argument("--release",action="store_true")
args=p.parse_args()
source=json.loads((ROOT/"content/source-inventory.json").read_text())
parity=json.loads((ROOT/"content/parity.json").read_text())
gates=json.loads((ROOT/"content/release-gates.json").read_text())
paths={x["legacyPath"] for x in source["services"]+source["pages"]}
paths.update(x["path"] for x in parity["jobs"])
paths.update([parity["editorial"]["featured"]["path"],"/hr-outsourcing-services-in-kenya/","/careers-powered-by-orchidhr/"])
errors=[]
for route in sorted(paths):
    f=DIST/route.strip("/")/"index.html"
    if not f.is_file(): errors.append("Missing legacy route "+route);continue
    h=f.read_text(encoding="utf-8")
    if 'noindex,nofollow' not in h: errors.append("Preview indexing guard missing "+route)
for route in ["/payroll-outsourcing/","/manpower-outsourcing/"]:
    h=(DIST/route.strip("/")/"index.html").read_text(encoding="utf-8")
    for tier in ["Bronze","Silver","Gold"]:
        if tier not in h: errors.append("Missing package "+route+" "+tier)
home=(DIST/"index.html").read_text(encoding="utf-8")
for term in ["Our clients","Benefits of outsourcing","What sets us apart","Get HR support","Workplace stories"]:
    if term.lower() not in home.lower(): errors.append("Missing homepage element "+term)
if parity["homepage"]["whatsapp"] not in home: errors.append("Missing verified WhatsApp channel")
if errors: raise SystemExit("\n".join(errors))
print(f"PASS: {len(paths)} reviewed legacy routes and public parity markers.")
blocked=[r for r in gates["required"] if r["status"]!="certified"]
print(f"Release gates: {len(blocked)} of {len(gates['required'])} not certified.")
if args.release and blocked:
    for row in blocked: print(row["phase"]+": "+row["item"]+" — "+row["evidence"])
    raise SystemExit("PRODUCTION BLOCKED: do not switch DNS, remove noindex or replace the live site.")
