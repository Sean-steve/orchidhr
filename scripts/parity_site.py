
"""Public parity layer. Only public, reviewed summaries; application data stays off Pages."""
import json
from datetime import datetime
from zoneinfo import ZoneInfo

def install(m):
    d=json.loads((m.ROOT/"content/parity.json").read_text())
    jobs=d["jobs"]
    manifest_path=m.ROOT/"content/media-manifest.json"
    media=json.loads(manifest_path.read_text()) if manifest_path.exists() else {"clients":[],"photos":[]}
    photos={p["id"]:p for p in media["photos"]}
    def photo(p,key,cls="service-photo"):
        row=photos.get(key)
        if not row:return ""
        return f'<img class="{cls}" src="{p}{m.esc(row["path"])}" alt="{m.esc(row["alt"])}" width="{row["width"]}" height="{row["height"]}" loading="lazy" decoding="async">'
    def client_gallery(p):
        if not media["clients"]:return ""
        return '<div class="client-logo-grid" aria-label="Client logos from the existing website">'+''.join(f'<div class="client-logo-card"><img src="{p}{m.esc(row["path"])}" width="{row["width"]}" height="{row["height"]}" alt="{m.esc(row["alt"])}" loading="lazy" decoding="async"></div>' for row in media["clients"])+'</div>'
    dates=["2026-12-10","2026-12-15","2026-12-10","2026-11-20","2026-11-04","2026-10-27","2026-10-12","2026-10-15","2026-11-04","2026-11-04"]
    cats=["Design","Sales","Marketing","Legal","Sales","Sales","Legal","Healthcare","Finance","Sales"]
    summaries=[
      "Improve SaaS interfaces and dashboards, create branded digital assets and motion graphics. Relevant design training, Figma, responsive design skills and a portfolio covering interface and motion work are required.",
      "Grow pet-food sales, manage client relationships and orders, report market activity. Relevant sales or business qualification and 1–2 years of sales experience; field travel may be required.",
      "Develop digital content, photography and video, manage social campaigns and report performance. Relevant qualification, 1–2 years of experience and a strong multimedia portfolio.",
      "General legal practice covering research, drafting and client advice. LLB, Kenya School of Law diploma, admission, valid practising certificate and 2–4 years post-admission experience.",
      "Lead territory sales, client acquisition, credit follow-up and team performance. Relevant qualification and 3–5 years of sales experience in manufacturing, construction or related work.",
      "Develop healthcare customer relationships, demonstrate products and meet targets. Relevant qualification and at least three years of medical sales, healthcare or related experience.",
      "Commercial, conveyancing and recovery work. LLB, Kenya School of Law diploma, admission, practising certificate and 3–6 years of relevant post-admission experience.",
      "Support supervised dental procedures, sterilisation, patient records and clinic administration. Relevant diploma or certificate or near completion; previous experience not required.",
      "Financial reporting, statutory compliance, audits, controls and cash-flow monitoring. Finance/accounting qualification, preferred CPA or ACCA, and 3–5 years relevant manufacturing or construction experience.",
      "Sell dental products, manage customer accounts, report sales and coordinate fulfilment. Relevant degree or diploma and at least three years of dental-industry sales experience."
    ]
    for j,date,cat,summary in zip(jobs,dates,cats,summaries):
        j.update(deadline=date,category=cat,summary=summary)
    esc=m.esc
    btn=m.btn
    heading=m.heading
    base=m.SITE
    old_home=m.home
    old_main=m.main
    old_nav=m.nav
    old_footer=m.footer
    old_page=m.page
    def ul(items):
        return '<ul class="checks">'+''.join('<li>'+esc(x)+'</li>' for x in items)+'</ul>'
    def tiles(items):
        return '<div class="parity-grid">'+''.join('<article class="parity-tile"><h3>'+esc(t)+'</h3><p>'+esc(s)+'</p></article>' for t,s in items)+'</div>'
    def group(title,items):
        return '<section class="parity-tile"><h3>'+esc(title)+'</h3>'+ul(items)+'</section>'
    def contact_link(p):
        return btn("Contact our team",p+"contact/")
    def home(p):
        hp=d["homepage"]
        extra='<section class="wrap section parity-section"><p class="eyebrow">Benefits of outsourcing</p><h2>Make more room for your core business.</h2>'+tiles(hp["benefits"])+'</section>'
        extra+='<section class="why"><div class="wrap"><p class="eyebrow">What sets us apart</p><h2>Local expertise. Meaningful results.</h2>'+tiles(hp["advantages"])+'<p class="lead impact-note">'+esc(hp["impact"])+'</p></div></section>'
        extra+='<section class="wrap section"><p class="eyebrow">Our clients</p><h2>Supporting businesses across sectors.</h2><p class="lead">From growing organisations to established employers, our work spans Kenya and the wider region.</p>'+btn("Explore our existing client showcase",base+"/#clients",True)+'</section>'
        # No invented client names or logos. Link to the live homepage while the archive is incomplete.
        extra=extra.replace(base+"/#clients",base+"/")
        if media["clients"]:
            extra=extra.replace(btn("Explore our existing client showcase",base+"/",True),client_gallery(p))
        page=old_home(p)
        if photos.get('meeting'):
            page=page.replace(m.PHOTO,p+photos['meeting']['path'])
        return page.replace('<section class="wrap audience">',extra+'<section class="wrap audience">',1).replace('Insights on people, work<br>and the future of HR.','Workplace stories.<br>Human experiences.').replace('HR insights · 01','HR insights · 01')
    def about(p):
        a=d["about"]
        return heading("People first. Business focused.",a["story"],"Who we are")+'<section class="wrap section"><div class="parity-grid">'+''.join('<article class="parity-tile"><h2>'+esc(t)+'</h2><p>'+esc(s)+'</p></article>' for t,s in [("Who we are",a["who"]),("Our mission",a["mission"]),("What we do","HR consulting, recruitment, payroll, workforce management and specialist advisory support.")])+'</div></section><section class="wrap section"><h2>Why choose OrchidHR?</h2>'+tiles(d["homepage"]["principles"])+'</section><section class="wrap section"><h2>Explore our solutions</h2>'+m.cards(p)+'</section>'+m.cta(p)
    def service_body(s):
        row=next(x for x in d["services"] if x["path"]==s["legacyPath"])
        def render(p):
            out=heading(s["title"],m.short[m.services.index(s)],"Our solutions")
            key={"/hr-outsourcing/":"professional","/hr-audit/":"audit","/recruitment/":"team","/payroll-outsourcing/":"documents","/manpower-outsourcing/":"manufacturing","/on-demand-services/":"professional","/orchid-hr-background-check-proposal/":"audit","/employer-of-record/":"meeting","/casual-labor-management/":"manufacturing"}.get(s['legacyPath'])
            if key in photos:out+='<div class="wrap media-feature">'+photo(p,key)+'</div>'
            out+='<section class="wrap section parity-section"><p class="eyebrow">Service overview</p><h2>Support designed around your business.</h2><p class="lead">'+esc(s["summary"])+'</p>'
            if row.get("sections"):
                out+='<div class="parity-grid">'+''.join(group(t,items) for t,items in row["sections"])+'</div>'
            if row.get("packages"):
                out+='<h2 class="package-heading">Choose your service package</h2><div class="package-grid">'+''.join('<article class="package"><p class="eyebrow">Service package</p><h3>'+esc(t)+'</h3>'+ul(items)+btn("Request package details",p+"get-quote/")+'</article>' for t,items in row["packages"])+'</div>'
            if row.get("note"): out+='<p class="note">'+esc(row["note"])+'</p>'
            out+='<h2 class="package-heading">Benefits for your business</h2>'+ul(row["benefits"])+contact_link(p)+'</section>'
            return out+m.cta(p)
        return render
    def job_state(j):
        today=datetime.now(ZoneInfo("Africa/Nairobi")).date().isoformat()
        return "deadline-passed" if j["deadline"]<today else "check-availability"
    def careers(p):
        cards=[]
        for j in jobs:
            state=job_state(j)
            status="Published deadline passed" if state=="deadline-passed" else "Confirm availability on original listing"
            cards.append('<article class="vacancy" data-category="'+esc(j["category"])+'" data-state="'+state+'"><div class="vacancy-meta">'+esc(j["category"])+' · '+esc(status)+'</div><h3>'+esc(j["title"])+'</h3><p>Published deadline: '+esc(j["deadline"])+'</p><a class="text-link" href="'+m.href(p,j["path"])+'">View role details →</a></article>')
        cats=sorted({j["category"] for j in jobs})
        return heading("Careers powered by OrchidHR","Discover professional and casual workforce opportunities.","Careers")+'<section class="wrap section"><div class="actions">'+btn("Complete live job board",base+"/job-openings/")+btn("Casual labour opportunities",p+"casual-laborers-careers/",True)+'</div><p class="note">Selected listings from the public board. This preview is not an authoritative vacancy register. Use the original listing to confirm current availability and apply.</p><div class="job-filters"><label>Search vacancies<input id="job-search" type="search" placeholder="Job title or keyword"></label><label>Category<select id="job-category"><option value="">All categories</option>'+''.join('<option>'+esc(c)+'</option>' for c in cats)+'</select></label><label>Deadline<select id="job-state"><option value="">All listings</option><option value="check-availability">Deadline not passed at build</option><option value="deadline-passed">Archived deadline</option></select></label></div><p id="job-count" role="status"></p><div class="vacancy-grid" id="vacancies">'+''.join(cards)+'</div><p id="job-empty" hidden>No matching listings.</p><p class="lead">For all vacancies, employment-type and location filters, use the live job board.</p>'+btn("Browse all jobs on the live website",base+"/job-openings/")+'</section>'
    def casual(p):
        return heading("Casual labour careers","Find flexible work opportunities through the original recruitment portal.","Careers")+'<section class="wrap section detail"><article><h2>Search casual opportunities</h2><p>The live portal offers keyword, location, remote-work and employment-type filters including freelance, full-time, internship, part-time and temporary work.</p>'+btn("Open live casual labour job board",base+"/casual-laborers-careers/")+'</article><aside><h3>Professional roles</h3>'+btn("Browse professional careers",p+"job-openings/",True)+'</aside></section>'
    def job_detail(j):
        def render(p):
            closed=job_state(j)=="deadline-passed"
            out=heading(j["title"],j["category"]+" · Published deadline "+j["deadline"],"Careers")
            out+='<section class="wrap section detail"><article><h2>Role overview</h2><p>'+esc(j["summary"])+'</p><p class="note">Summary of the original public posting. The complete job description, requirements and application instructions are on the original listing.</p>'+btn("Read original job description",j["source"],True)
            if closed: out+='<p class="notice">The published application deadline has passed. Check the complete live board for other opportunities.</p>'
            else: out+='<p class="notice">Confirm that the role is still accepting applications. Applications, including CV upload and consent, remain on the original site.</p>'+btn("Apply on original website",j["source"])
            return out+'</article><aside><h3>Other opportunities</h3>'+btn("Return to careers",p+"job-openings/",True)+'</aside></section>'
        return render
    f=d["editorial"]["featured"]
    def insights(p):
        return heading("Off the Record",d["editorial"]["tagline"],"Insights")+'<section class="wrap section"><article class="feature-story"><p class="eyebrow">Featured workplace story</p><h2>'+esc(f["title"])+'</h2><p>'+esc(f["summary"])+'</p>'+btn("Read the story",m.href(p,f["path"]))+'</article><p class="lead">Explore the existing publication for the complete archive.</p>'+btn("Visit the original Off the Record",base+"/off-the-record/",True)+'</section>'
    def article(p):
        return heading(f["title"],d["editorial"]["tagline"],"Off the Record")+'<section class="wrap section detail"><article><h2>About this story</h2><p>'+esc(f["summary"])+'</p><p>Explore how an unexpected departure exposes gaps in workload planning, job scope, handover and recruitment. The original story remains available on the current website.</p>'+btn("Read the complete original story",f["source"])+'</article><aside>'+btn("More insights",p+"off-the-record/",True)+'</aside></section>'
    def contact(p):
        phone=d["contacts"]["generalPhone"]
        return heading("Contact us","Tell us how we can support your organisation.","Get in touch")+'<section class="wrap section detail"><article><h2>Make an inquiry</h2><p>Use our existing enquiry form to send your name, email, subject and message securely through the current website.</p>'+btn("Open the current contact form",base+"/contact/")+'<p class="note">The preview does not collect or store submissions.</p></article><aside><h3>Contact details</h3><a href="tel:'+phone+'">+254 727 218 353</a><a href="mailto:'+esc(m.EMAIL)+'">'+esc(m.EMAIL)+'</a><p>Nairobi, Kenya</p><a href="'+esc(d["homepage"]["whatsapp"])+'">Follow our WhatsApp channel →</a></aside></section>'
    def quote(p):
        return heading("Request a quote","Tailored HR, payroll and recruitment solutions for startups, SMEs and enterprises.","Get a quote")+'<section class="wrap section"><h2>How it works</h2><div class="steps">'+''.join('<article><span>'+str(i+1).zfill(2)+'</span><h3>'+esc(t)+'</h3></article>' for i,t in enumerate(d["contacts"]["quoteSteps"]))+'</div><div class="actions">'+btn("Request a quote on the current website",base+"/get-quote/")+btn("Call +254 782 485 865","tel:"+d["contacts"]["quotePhone"],True)+'</div><p class="note">Quote enquiries remain on the existing website until the replacement workflow is approved.</p></section><section class="wrap section"><h2>Why choose OrchidHR?</h2>'+tiles(d["homepage"]["principles"])+'</section>'
    def footer(p):
        original=old_footer(p)
        support='<details class="support"><summary>Get HR support</summary><div><h3>How can we help?</h3><a href="'+p+'get-quote/">HR outsourcing or recruitment support</a><a href="'+p+'job-openings/">Job opportunities</a><a href="'+esc(d["homepage"]["whatsapp"])+'">Follow our WhatsApp channel</a><a href="'+base+'/contact/">Existing contact and support</a></div></details>'
        return original.replace('</footer>','</footer>'+support).replace('<p>Nairobi, Kenya</p>','<p>Nairobi, Kenya</p><a href="tel:'+d["contacts"]["generalPhone"]+'">+254 727 218 353</a><a href="'+esc(d["homepage"]["whatsapp"])+'">WhatsApp channel</a>')
    # Resolve the legacy routes on Pages, even without a server-side redirect engine.
    def main():
        old_main()
        m.page("Our services","Explore all nine HR solutions.","/hr-outsourcing-services-in-kenya/",lambda p:heading("Our services","People solutions aligned to your needs.","Solutions")+'<section class="wrap section">'+m.cards(p)+'</section>'+m.cta(p))
        m.page("Careers powered by OrchidHR","Find professional opportunities.","/careers-powered-by-orchidhr/",careers)
        m.page("Casual labour careers","Find flexible opportunities.","/casual-laborers-careers/",casual)
        for j in jobs:
            m.page(j["title"],j["summary"],j["path"],job_detail(j))
        m.page(f["title"],f["summary"],f["path"],article)
        # Rebuild the homepage editorial feature with a direct local story route.
        file=m.DIST/"index.html"
        html=file.read_text(encoding="utf-8")
        start=html.find('<div class="insight-grid">')
        if start!=-1:
            end=html.find('</div></section>',start)
            if end!=-1:
                replacement='<div class="feature-story"><p class="eyebrow">Featured story</p><h3>'+esc(f["title"])+'</h3><p>'+esc(f["summary"])+'</p>'+btn("Read the story",m.href("./",f["path"]))+'</div>'
                html=html[:start]+replacement+html[end+6:]
        file.write_text(html,encoding="utf-8")
        # Pages remains noindex. Production cutover requires separately reviewed redirect map.
        print("Parity preview:",len(list(m.DIST.rglob("index.html"))),"pages")
    m.home=home;m.about=about;m.service_body=service_body;m.careers=careers;m.insights=insights;m.contact=contact;m.quote=quote;m.footer=footer;m.main=main
