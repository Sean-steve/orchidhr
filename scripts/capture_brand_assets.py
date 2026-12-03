"""Inventory public OrchidHR media only; no form submission or authentication."""
import hashlib,json,re,time
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/".capture"/"media"
OUT.mkdir(parents=True,exist_ok=True)
BASE="https://orchidhr.co.ke"
AGENT="OrchidHR-AssetAudit/1.0"
LIMIT=12*1024*1024
class SameOrigin(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        u=urlsplit(newurl)
        if u.scheme!="https" or u.netloc!="orchidhr.co.ke": raise ValueError("External redirect blocked")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
opener=build_opener(SameOrigin())
def fetch(url):
    with opener.open(Request(url,headers={"User-Agent":AGENT}),timeout=20) as r:
        body=r.read(LIMIT+1)
        if len(body)>LIMIT: raise ValueError("Response too large")
        return body
robots=RobotFileParser()
robots.parse(fetch(BASE+"/robots.txt").decode("utf-8","replace").splitlines())
def get(url):
    if not robots.can_fetch(AGENT,url): raise ValueError("robots.txt disallows URL")
    time.sleep(max(1.2,robots.crawl_delay(AGENT) or robots.crawl_delay("*") or 0))
    return fetch(url)
def normalize(url):
    if not url:return None
    u=urlsplit(urljoin(BASE,url.strip()))
    if u.scheme!="https" or u.netloc!="orchidhr.co.ke" or not u.path.startswith("/wp-content/uploads/"):return None
    if not re.search(r"\.(jpe?g|png|webp|gif|avif)$",u.path,re.I):return None
    return BASE+u.path
def images(node):
    result=[]
    for img in node.select("img"):
        variants=[]
        for key in ("src","data-src","data-lazy-src","data-original"):
            v=normalize(img.get(key,""))
            if v and v not in variants:variants.append(v)
        for key in ("srcset","data-srcset"):
            for item in img.get(key,"").split(","):
                if item.strip():
                    v=normalize(item.strip().split()[0])
                    if v and v not in variants:variants.append(v)
        if variants:result.append({"alt":img.get("alt",""),"title":img.get("title",""),"urls":variants})
    return result
def inspect():
    soup=BeautifulSoup(get(BASE+"/"),"html.parser")
    rows=images(soup)
    client=[]
    for heading in soup.find_all(["h1","h2","h3","h4","h5","h6"]):
        if heading.get_text(" ",strip=True).lower()=="our clients":
            # Inspect the heading's Elementor container and following siblings;
            # only classify images from an explicitly associated image carousel.
            candidates=[]
            for parent in list(heading.parents)[:7]:
                for carousel in parent.select(".elementor-widget-image-carousel,.elementor-widget-media-carousel,.elementor-widget-loop-carousel,.elementor-image-carousel"):
                    names=[h.get_text(" ",strip=True) for h in parent.find_all(["h1","h2","h3","h4","h5","h6"])]
                    if len(names)<=3 and "Our Clients" in names:
                        candidates.extend(images(carousel))
                if candidates:break
            if candidates:client=candidates;break
    # Preserve source variants, not guessed company names.
    print("HOME IMAGES",json.dumps(rows,ensure_ascii=True))
    print("CLIENT CAROUSEL",json.dumps(client,ensure_ascii=True))
    manifest={"homepage":BASE+"/","homepageImages":rows,"clientCarousel":client,"logoCandidates":[],"knownPhotos":[]}
    logo_urls=[]
    for row in rows:
        for u in row["urls"]:
            if "orchid" in u.lower() and "logo" in u.lower():
                logo_urls.extend([u,re.sub(r"-\d+x\d+(?=\.webp$)","",u)])
    logo_urls.extend([BASE+"/wp-content/uploads/2025/07/cropped-6.png-Orchid-logo.webp",BASE+"/wp-content/uploads/2025/07/cropped-6.png-Orchid-logo-155x52.webp"])
    expected="344921692eda0debc79401b1a086033018e88a582ca21db6fc67dbb762ec4e1a"
    for u in list(dict.fromkeys(logo_urls))[:8]:
        try:
            body=get(u)
            with Image.open(BytesIO(body)) as im:
                im.verify()
            digest=hashlib.sha256(body).hexdigest()
            row={"url":u,"sha256":digest,"bytes":len(body),"exactUpload":digest==expected}
            manifest["logoCandidates"].append(row)
            if digest==expected:(OUT/"orchidhr-logo.webp").write_bytes(body)
        except Exception as e:manifest["logoCandidates"].append({"url":u,"error":str(e)})
    known=[("home-meeting",BASE+"/wp-content/uploads/elementor/thumbs/pexels-divinetechygirl-1181421-scaled-rddthde85swm9uk8zr2zue7dv1i6tm7cequix17onc.jpg"),("home-payroll",BASE+"/wp-content/uploads/2025/08/Five-Reasons-to-Optimize-Your-Payroll-with-Outsourcing-Solutions.jpg")]
    for name,u in known:
        try:
            body=get(u)
            with Image.open(BytesIO(body)) as im:
                w,h=im.size;im.verify()
            (OUT/(name+".jpg")).write_bytes(body)
            manifest["knownPhotos"].append({"url":u,"name":name,"sha256":hashlib.sha256(body).hexdigest(),"width":w,"height":h})
        except Exception as e:manifest["knownPhotos"].append({"url":u,"name":name,"error":str(e)})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2))
    print("LOGO AND PHOTOS",json.dumps({"logoCandidates":manifest["logoCandidates"],"knownPhotos":manifest["knownPhotos"]}))
if __name__=="__main__":inspect()
