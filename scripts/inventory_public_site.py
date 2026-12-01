#!/usr/bin/env python3
"""Bounded, read-only public website inventory; output stays outside Git."""
import argparse
import hashlib
import json
import time
from collections import deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen, HTTPRedirectHandler, build_opener
from urllib.robotparser import RobotFileParser

ORIGIN = "https://orchidhr.co.ke"
AGENT = "OrchidHR-ContentAudit/1.0"
LIMIT = 8 * 1024 * 1024
BLOCK = ("/wp-admin", "/wp-login", "/wp-json", "/xmlrpc", "/cart", "/checkout", "/my-account")
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.assets, self.meta = set(), set(), {}
        self.title, self.in_title = "", False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"): self.links.add(a["href"])
        if tag in ("img", "source"):
            for key in ("src", "data-src"):
                if a.get(key): self.assets.add(a[key])
            for item in (a.get("srcset") or "").split(","):
                if item.strip(): self.assets.add(item.strip().split()[0])
        if tag == "title": self.in_title = True
        if tag == "meta" and a.get("name") in ("description", "robots") and a.get("content"):
            self.meta[a["name"]] = a["content"]
        if tag == "link" and a.get("rel") == "canonical": self.meta["canonical"] = a.get("href")
    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title += data

def safe_url(base, value):
    u = urlsplit(urljoin(base, value))
    if u.scheme != "https" or u.netloc != "orchidhr.co.ke" or u.query:
        return None
    if any(u.path.lower().startswith(p) for p in BLOCK): return None
    return ORIGIN + (u.path or "/")

class LocalRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = safe_url(req.full_url, newurl)
        if target is None or target != req.full_url: raise ValueError("Redirect requires manual review")
        return super().redirect_request(req, fp, code, msg, headers, target)

opener = build_opener(LocalRedirect())
def retrieve(url):
    with opener.open(Request(url, headers={"User-Agent": AGENT}), timeout=20) as res:
        body = res.read(LIMIT + 1)
        if len(body) > LIMIT: raise ValueError("Response too large")
        return res.geturl(), res.headers.get_content_type(), body

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--max-pages", type=int, default=100, choices=range(1, 501), metavar="1..500")
    p.add_argument("--delay", type=float, default=1.5)
    p.add_argument("--output", type=Path, default=Path(".capture"))
    args = p.parse_args()
    if args.delay < 1: p.error("Delay must be at least one second")
    if not args.output.resolve().is_relative_to(Path(".capture").resolve()):
        p.error("Output must be inside the ignored .capture directory")
    args.output.mkdir(parents=True, exist_ok=True)
    robots = RobotFileParser()
    # Fail closed if robots cannot be obtained; do not bypass restrictions.
    _, _, rules = retrieve(ORIGIN + "/robots.txt")
    robots.parse(rules.decode("utf-8", "replace").splitlines())
    delay = max(args.delay, robots.crawl_delay(AGENT) or 0, robots.crawl_delay("*") or 0)
    data = json.loads((Path(__file__).resolve().parents[1] / "content/source-inventory.json").read_text())
    seeds = [ORIGIN + "/"] + [row["source"] for row in data["services"] + data["pages"] + data["jobExamples"]]
    pending, seen, records = deque(dict.fromkeys(seeds)), set(), []
    while pending and len(seen) < args.max_pages:
        url = pending.popleft()
        if url in seen: continue
        seen.add(url)
        row = {"url": url}
        try:
            if not robots.can_fetch(AGENT, url): raise ValueError("Blocked by robots.txt")
            time.sleep(delay)
            final, kind, body = retrieve(url)
            if not robots.can_fetch(AGENT, final): raise ValueError("Redirect destination blocked")
            row.update({"finalUrl": final, "contentType": kind, "sha256": hashlib.sha256(body).hexdigest()})
            if kind == "text/html":
                parser = Links()
                parser.feed(body.decode("utf-8", "replace"))
                links = sorted({x for v in parser.links if (x := safe_url(final, v))})
                assets = sorted({x for v in parser.assets if (x := safe_url(final, v))})
                row.update({"title": parser.title.strip(), "meta": parser.meta, "links": links, "assets": assets})
                filename = hashlib.sha256(url.encode()).hexdigest() + ".html"
                (args.output / filename).write_bytes(body)
                row["snapshot"] = filename
                pending.extend(x for x in links if x not in seen and not urlsplit(x).path.lower().endswith((".pdf", ".zip", ".jpg", ".png", ".webp", ".docx", ".xlsx")))
            row["status"] = "retrieved"
        except Exception as exc:
            row.update({"status": "failed", "error": str(exc)})
        records.append(row)
    (args.output / "manifest.json").write_text(json.dumps({"pages": records, "remaining": len(set(pending) - seen)}, indent=2))
    print(f"Recorded {len(records)} URLs; review {args.output / 'manifest.json'} before migration.")

if __name__ == "__main__":
    main()
