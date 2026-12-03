"""Build a dependency-free, static OrchidHR staging website."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
data = json.loads((ROOT / "content/source-inventory.json").read_text())
services = data["services"]
SITE = data["source"]
EMAIL = data["contacts"]["email"]
PHOTO = SITE + "/wp-content/uploads/elementor/thumbs/pexels-divinetechygirl-1181421-scaled-rddthde85swm9uk8zr2zue7dv1i6tm7cequix17onc.jpg"
icons = ["M4 20v-2a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4v2 M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8", "M5 4h14v16H5z M8 9h8 M8 13h8 M8 17h5", "M10 3a7 7 0 1 0 0 14 7 7 0 0 0 0-14 M15 15l6 6", "M3 6h18v12H3z M7 12h10 M12 8v8", "M3 20h18 M5 20V9l7-5 7 5v11 M9 20v-6h6v6", "M12 2v4 M12 18v4 M2 12h4 M18 12h4 M7 7l10 10 M17 7L7 17", "M12 3l8 3v6c0 5-4 8-8 10-4-2-8-5-8-10V6z M8 12l3 3 5-6", "M3 6h18v14H3z M8 6V3h8v3 M3 12h18", "M3 12h18 M5 12V9a7 7 0 0 1 14 0v3 M3 16h18 M8 20h8"]
short = ["Complete people operations, from compliance to employee development.", "Identify HR risks and strengthen your policies and practices.", "Find and engage the right talent through flexible recruitment models.", "Accurate payroll administration and statutory deductions.", "Flexible staffing for operational and project needs.", "Specialist HR support, whenever your business needs it.", "Role-relevant verification to support informed hiring decisions.", "Hire in Kenya with local employment and payroll support.", "Source and manage temporary teams with practical workforce support."]

def esc(x): return escape(str(x), quote=True)
def href(prefix, path): return prefix + path.lstrip("/") if path != "/" else prefix
def icon(i): return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><path d="{icons[i]}"/></svg>'
def btn(label, url, secondary=False): return f'<a class="btn{" btn-outline" if secondary else ""}" href="{esc(url)}">{esc(label)} <span aria-hidden="true">↗</span></a>'
def logo(p): return f'<img class="logo" src="{p}brand/orchidhr-logo.png" width="232" height="93" alt="OrchidHR Outsourcing">'
def nav(p):
    return f'<header class="header"><div class="wrap nav"><a href="{p}" aria-label="OrchidHR home">{logo(p)}</a><button class="nav-toggle" aria-expanded="false" aria-controls="navlinks">Menu</button><nav id="navlinks" aria-label="Main navigation"><a href="{p}hr-outsourcing-2/">About</a><details><summary>Solutions</summary><div class="dropdown">{"".join(f"<a href=\"{href(p,s["legacyPath"])}\">{esc(s["title"])}</a>" for s in services)}<a href="{p}solutions/">All solutions</a></div></details><a href="{p}industries/">Industries</a><a href="{p}job-openings/">Careers</a><a href="{p}off-the-record/">Insights</a><a href="{p}contact/">Contact</a>{btn("Get a quote", p+"get-quote/")}</nav></div></header>'
def footer(p):
    links = "".join(f'<a href="{href(p,s["legacyPath"])}">{esc(s["title"])}</a>' for s in services)
    return f'<footer><div class="wrap foot-grid"><div>{logo(p)}<p>HR, payroll and workforce solutions for businesses across Eastern Africa.</p></div><div><h3>Explore</h3><a href="{p}hr-outsourcing-2/">About us</a><a href="{p}job-openings/">Careers</a><a href="{p}off-the-record/">Off the Record</a><a href="{p}contact/">Contact</a></div><div><h3>Our solutions</h3><div class="foot-links">{links}</div></div><div><h3>Get in touch</h3><p>Nairobi, Kenya</p><a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a><p>{esc(data["contacts"]["postal"])}</p></div></div><div class="wrap copyright">© OrchidHR Outsourcing</div></footer>'
def page(title, desc, path, body):
    relative = path.strip("/")
    p = "../" * len(relative.split("/")) if relative else "./"
    body = body(p)
    out = DIST / relative / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{esc(title)} | OrchidHR Outsourcing</title><meta name="description" content="{esc(desc)}"><link rel="stylesheet" href="{p}assets/site.css"><script defer src="{p}assets/site.js"></script></head><body><a class="skip" href="#main">Skip to content</a>{nav(p)}<main id="main">{body}</main>{footer(p)}</body></html>', encoding="utf-8")
def cards(p):
    order = [0,3,2,1,4,7,6,8,5]
    return '<div class="service-grid">' + "".join(f'<a class="service-card" href="{href(p,services[i]["legacyPath"])}"><span class="icon">{icon(i)}</span><div><h3>{esc(services[i]["title"])}</h3><p>{esc(short[i])}</p></div><span class="arrow" aria-hidden="true">→</span></a>' for i in order) + '</div>'
def cta(p): return f'<section class="cta"><div class="wrap cta-inner"><h2>Focus on growing your business.<br>We’ll take care of your people.</h2>{btn("Request a consultation",p+"get-quote/",True)}</div></section>'
def heading(title, description, label="OrchidHR"):
    return f'<section class="page-head"><div class="wrap narrow"><p class="eyebrow">{esc(label)}</p><h1>{esc(title)}</h1><p class="lead">{esc(description)}</p></div></section>'
def home(p):
    return f'''<section class="hero"><div class="wrap hero-grid"><div class="hero-copy"><p class="eyebrow">HR solutions · Eastern Africa</p><h1>Your people.<br>Our expertise.<br><span>Extraordinary results.</span></h1><p class="lead">Strategic HR, recruitment, payroll and workforce solutions that help businesses attract, manage and retain the right talent.</p><div class="actions">{btn("Explore our solutions",p+"solutions/")}{btn("Request a consultation",p+"get-quote/",True)}</div></div><div class="hero-media"><img src="{esc(PHOTO)}" width="1000" height="500" alt="Professionals meeting around a conference table" fetchpriority="high"><div class="media-caption"><span class="dot"></span> People first. Business focused.</div></div></div></section>
    <section class="impact"><div class="wrap metrics"><div><strong>Since 2010</strong><span>People solutions</span></div><div><strong>50+</strong><span>Businesses supported</span></div><div><strong>500+</strong><span>Professionals placed</span></div></div></section>
    <section class="section wrap" id="solutions"><div class="section-intro"><div><p class="eyebrow">Our solutions</p><h2>Comprehensive people solutions<br>for a thriving workforce.</h2></div><p>Flexible HR services designed to help your business operate effectively and develop its people.</p></div>{cards(p)}</section>
    <section class="wrap audience"><article class="employers"><p class="eyebrow">For employers</p><h2>Build a stronger workforce.</h2><p>Access flexible HR, recruitment and payroll expertise aligned with your business goals.</p>{btn("Partner with us",p+"get-quote/",True)}</article><article class="candidates"><p class="eyebrow">For job seekers</p><h2>Find your next opportunity.</h2><p>Explore job opportunities and take the next step in your career.</p>{btn("Explore opportunities",p+"job-openings/")}</article></section>
    <section class="section wrap industry"><div><p class="eyebrow">Industries</p><h2>People solutions across sectors.</h2></div><div class="tags">{"".join(f'<a href="{p}industries/">{esc(t)}</a>' for t in ["Financial services","Technology","NGOs","Manufacturing","Logistics","Retail","Construction","Events"])}</div></section>
    <section class="why"><div class="wrap why-grid"><div class="why-art"><span>People<br>first.</span><small>Business focused.</small></div><div><p class="eyebrow">Why OrchidHR</p><h2>A trusted partner for growth.</h2><ul class="checks">{"".join(f"<li>{esc(x)}</li>" for x in data["company"]["differentiators"])}</ul><a class="text-link" href="{p}hr-outsourcing-2/">Discover our approach →</a></div></div></section>
    <section class="section wrap"><div class="section-intro"><div><p class="eyebrow">Off the Record</p><h2>Insights on people, work<br>and the future of HR.</h2></div><a class="text-link" href="{p}off-the-record/">Explore insights →</a></div><div class="insight-grid">{"".join(f'<article><span class="eyebrow">HR insights · {i+1:02}</span><h3>{esc(t)}</h3><a class="text-link" href="{p}off-the-record/">Explore articles →</a></article>' for i,t in enumerate(data["editorial"]["titles"][:3]))}</div></section>{cta(p)}'''
def service_body(s):
    i=services.index(s)
    def render(p):
        return heading(s["title"],short[i],"Our solutions")+f'<section class="wrap section detail"><article><p class="eyebrow">How we can help</p><h2>Support tailored to your business</h2><p>{esc(s["summary"])}</p><div class="actions">{btn("Discuss your requirements",p+"get-quote/")}</div></article><aside><h3>Explore more solutions</h3>{"".join(f"<a href=\"{href(p,x["legacyPath"])}\">{esc(x["title"])} →</a>" for x in services if x != s)}</aside></section>'+cta(p)
    return render
def contact(p):
    return heading("Let’s talk about your people needs.","Connect with our team to discuss HR, payroll, recruitment and workforce support.","Get in touch")+f'<section class="wrap section detail"><article><h2>Contact OrchidHR</h2><p>Nairobi, Kenya</p><p>{esc(data["contacts"]["postal"])}</p><p><a class="text-link" href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></p>{btn("Email our team","mailto:"+EMAIL)}</article><aside><h3>Looking for a job?</h3><p>Browse the current recruitment portal for available opportunities.</p>{btn("Explore careers",p+"job-openings/")}</aside></section>'
def quote(p):
    return heading("Let’s find the right HR solution.","Tell us about your organisation and the support you need.","Request a quote")+f'<section class="wrap section detail"><article><h2>Start a conversation</h2><p>Include your organisation name, the service you are interested in, and a brief description of your requirements in your email.</p>{btn("Request a quote by email","mailto:"+EMAIL+"?subject=OrchidHR%20service%20enquiry")}<p class="note">Your email client will open. No information is stored by this preview.</p></article><aside><h3>Our solutions</h3><p>Explore all nine service categories before getting in touch.</p><a class="text-link" href="{p}solutions/">View solutions →</a></aside></section>'
def careers(p):
    return heading("Find your next opportunity.","Explore recruitment opportunities powered by OrchidHR.","Careers")+f'<section class="wrap section audience"><article class="candidates"><h2>Professional opportunities</h2><p>Visit the existing job board for verified vacancy details and application instructions.</p>{btn("View current job board",SITE+"/job-openings/")}</article><article class="candidates"><h2>Casual labour careers</h2><p>Explore casual workforce opportunities through the existing recruitment channels.</p>{btn("View casual labour careers",SITE+"/casual-laborers-careers/")}</article></section>'
def insights(p):
    return heading("Off the Record","Perspectives on HR, leadership and the world of work.","Insights")+f'<section class="wrap section"><div class="insight-grid">{"".join(f"<article><p class=\"eyebrow\">HR insights</p><h3>{esc(t)}</h3></article>" for t in data["editorial"]["titles"])}</div><p class="lead">Read the full articles on the existing publication.</p>{btn("Visit Off the Record",SITE+"/off-the-record/")}</section>'
def about(p):
    return heading("People first. Business focused.","OrchidHR Outsourcing combines strategic HR expertise with technology-enabled service delivery.","About us")+f'<section class="wrap section detail"><article><h2>Supporting organisations since 2010</h2><p>{esc(data["company"]["positioning"])}</p><p>{esc(data["company"]["missionSummary"])}</p></article><aside><h3>What sets us apart</h3><ul class="checks">{"".join(f"<li>{esc(t)}</li>" for t in data["company"]["differentiators"])}</ul></aside></section>'+cta(p)
def industries(p):
    return heading("People solutions across sectors.","Flexible HR services aligned to operational needs.","Industries")+f'<section class="wrap section"><div class="insight-grid">{"".join(f"<article><h3>{esc(t)}</h3><p>Explore workforce, recruitment and people operations support.</p><a class=\"text-link\" href=\"{p}solutions/\">Our solutions →</a></article>" for t in ["Financial services","Technology","NGOs","Manufacturing","Logistics","Retail","Construction","Events"])}</div></section>'+cta(p)

def main():
    if DIST.exists(): shutil.rmtree(DIST)
    shutil.copytree(ROOT / "site/assets", DIST / "assets")
    (DIST/"brand").mkdir()
    if (ROOT/"public/media").is_dir():
        shutil.copytree(ROOT/"public/media",DIST/"media")
    shutil.copyfile(ROOT/"public/brand/orchidhr-logo.png", DIST/"brand/orchidhr-logo.png")
    # Prefer the exact owner-supplied original when available.
    original=ROOT/"public/brand/orchidhr-logo.webp"
    if original.exists():
        shutil.copyfile(original,DIST/"brand/orchidhr-logo.webp")
    page("HR outsourcing and workforce solutions", "HR, payroll and recruitment solutions across Eastern Africa.", "/", home)
    page("About us","People-first HR consulting.","/hr-outsourcing-2/",about)
    page("Our solutions","Explore nine HR and workforce services.","/solutions/",lambda p: heading("Comprehensive people solutions","Find the support your organisation needs.","Our solutions")+'<section class="wrap section">'+cards(p)+'</section>'+cta(p))
    for s in services: page(s["title"],short[services.index(s)],s["legacyPath"],service_body(s))
    page("Industries","Workforce solutions across sectors.","/industries/",industries)
    page("Careers","Explore job opportunities.","/job-openings/",careers)
    page("Casual labour careers","Temporary workforce opportunities.","/casual-laborers-careers/",careers)
    page("Off the Record","HR insights and perspectives.","/off-the-record/",insights)
    page("Contact","Contact OrchidHR Outsourcing.","/contact/",contact)
    page("Get a quote","Discuss your HR requirements.","/get-quote/",quote)
    (DIST/"robots.txt").write_text("User-agent: *\nDisallow: /\n",encoding="utf-8")
    (DIST/".nojekyll").touch()
    if original.exists():
        for f in DIST.rglob("*.html"):
            f.write_text(f.read_text(encoding="utf-8").replace("brand/orchidhr-logo.png","brand/orchidhr-logo.webp").replace('width="232" height="93"','width="638" height="214"'),encoding="utf-8")
    print("Built",len(list(DIST.rglob("index.html"))),"pages to",DIST)

if __name__ == "__main__":
    import sys
    from parity_site import install
    install(sys.modules[__name__])
    main()
