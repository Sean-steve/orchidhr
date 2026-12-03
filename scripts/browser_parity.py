"""Real Chromium checks for the static Pages preview; captures review screenshots."""
import os, threading
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/".capture"/"browser"
out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root/"dist")))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for name,w,h in [("desktop",1440,1000),("mobile",390,844)]:
        page=browser.new_page(viewport={"width":w,"height":h})
        page.on("pageerror",lambda e: print("Page error:",e))
        page.goto(base+"/",wait_until="domcontentloaded")
        page.locator("h1").wait_for()
        hero=page.locator(".hero-seamless")
        assert hero.count()==1
        assert page.locator(".hero-photo img").evaluate("(im)=>im.complete && im.naturalWidth>0") if page.locator(".hero-photo img").evaluate("(im)=>im.complete") else page.locator(".hero-photo img").evaluate("(im)=>im.decode().then(()=>im.naturalWidth>0)")
        assert page.locator(".hero-photo").evaluate("(el)=>getComputedStyle(el).clipPath.startsWith(\"ellipse\")")
        assert page.locator(".hero-media").evaluate("(el)=>getComputedStyle(el).borderRadius===\"0px\"")
        assert page.locator(".hero-copy .actions a").count()==2
        assert page.locator(".client-logo-grid img").count()==23
        page.screenshot(path=str(out/(name+"-hero.png")),timeout=30000)
        assert page.locator("h1").count()==1
        assert page.locator(".logo").first.evaluate("(img)=>img.complete && img.naturalWidth>0")
        assert page.locator("body").evaluate("(el)=>el.scrollWidth <= innerWidth+2"),name+" homepage horizontal overflow"
        page.screenshot(path=str(out/(name+"-home.png")),full_page=True,timeout=30000)
        if name=="mobile":
            page.locator(".nav-toggle").click()
            assert page.locator("#navlinks").is_visible()
        page.goto(base+"/payroll-outsourcing/")
        assert page.locator(".package").count()==3
        page.screenshot(path=str(out/(name+"-payroll.png")),full_page=True)
        page.goto(base+"/job-openings/")
        assert page.locator(".vacancy").count()==10
        page.locator("#job-search").fill("Digital Marketer")
        assert page.locator(".vacancy:visible").count()==1
        page.locator("#job-search").fill("no such vacancy")
        assert page.locator("#job-empty").is_visible()
        page.locator("#job-search").fill("")
        page.locator("#job-category").select_option("Legal")
        assert page.locator(".vacancy:visible").count()==2
        page.screenshot(path=str(out/(name+"-careers.png")),full_page=True)
        page.goto(base+"/off-the-record/")
        assert page.get_by_text("The Desk That Went Quiet",exact=False).first.is_visible()
        page.goto(base+"/contact/")
        assert page.get_by_role("link",name="Open the current contact form").is_visible()
        page.close()
    browser.close()
server.shutdown()
print("PASS: desktop and mobile homepage, package cards, job filtering and contact continuity.")
