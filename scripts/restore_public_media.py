"""Restore source-confirmed public media to the staging repository.

Only named assets seen in the public homepage HTML are eligible. No new client
claims or stock replacements. Preserve the owner-supplied logo independently.
"""
import hashlib,json,re
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageOps,ImageDraw
from bs4 import BeautifulSoup
from capture_brand_assets import ROOT,BASE,get,normalize,images

CLIENT_NAMES=[
"nova-Copy-Copy-Copy.jpg","WhatsApp-Image-2025-08-19-at-14.15.36_d3d93219.jpg","ENOVE-LOGO-Copy.png",
"SFL-PRODUCTS-LIMITED-Copy.jpeg","Voono-Dark-1-1-1-scaled.png","trans-Africa.png",
"WhatsApp-Image-2025-08-13-at-15.04.32_0b0b33ee.jpg","WhatsApp-Image-2025-08-19-at-12.24.10_3fb95ff8.jpg",
"WhatsApp-Image-2025-08-19-at-12.42.02_4b09ba9f.jpg","WhatsApp-Image-2025-08-18-at-11.23.31_2ec6086a.jpg",
"WhatsApp-Image-2025-08-18-at-11.22.01_47dd6ea1.jpg","WhatsApp-Image-2025-08-18-at-11.20.50_b9cb8f6d.jpg",
"WhatsApp-Image-2025-08-18-at-11.20.33_d10ce314.jpg","WhatsApp-Image-2025-08-18-at-11.20.11_ffc28997.jpg",
"WhatsApp-Image-2025-08-18-at-11.19.49_f6fddb06.jpg","WhatsApp-Image-2025-08-18-at-11.19.29_95e3b13c.jpg",
"WhatsApp-Image-2025-08-18-at-11.19.09_ee3aa785.jpg","WhatsApp-Image-2025-08-19-at-13.40.05_8fd14686-1-1-1.jpg",
"WhatsApp-Image-2025-08-18-at-11.18.23_dc16a208.jpg","WhatsApp-Image-2025-08-18-at-11.17.51_92ddc023.jpg",
"WhatsApp-Image-2025-08-18-at-11.17.29_80c3c0e6.jpg","WhatsApp-Image-2025-08-18-at-11.16.28_a499d18b.jpg",
"WhatsApp-Image-2025-08-19-at-13.41.49_34670b67-1.jpg"]
PHOTO_PREFIXES={
"meeting":("pexels-divinetechygirl-1181421-scaled-","Professionals in a workplace meeting"),
"professional":("vecteezy_satisfied-young-professional-businessman-working_47268994-","Business professional working at a desk"),
"audit":("vecteezy_business-documents-auditor-businesswoman-checking-searching_46670720-","Professional reviewing business documents"),
"team":("pexels-divinetechygirl-1181433-","Workplace collaboration"),
"documents":("pexels-sora-shimazaki-5673502-","Office and document work"),
"manufacturing":("all-black-team-engineers-comparing-solar-panels-designs-laptop-","Engineers collaborating in a manufacturing workplace"),
}
DEST=ROOT/"public"/"media"
REVIEW=ROOT/".capture"/"media-review"
EXPECTED="344921692eda0debc79401b1a086033018e88a582ca21db6fc67dbb762ec4e1a"

def digest(data): return hashlib.sha256(data).hexdigest()
def restore(url,key,role,alt):
    body=get(url)
    with Image.open(BytesIO(body)) as source:
        if source.width*source.height>30_000_000:raise ValueError("Image pixel limit exceeded")
        im=ImageOps.exif_transpose(source).convert("RGBA" if role=="client" else "RGB")
        im.thumbnail((560,240) if role=="client" else (1280,850),Image.Resampling.LANCZOS)
        dest=DEST/role/(key+".webp")
        dest.parent.mkdir(parents=True,exist_ok=True)
        im.save(dest,"WEBP",lossless=role=="client",quality=86,method=6)
        w,h=im.size
    return {"id":key,"role":role,"path":str(dest.relative_to(ROOT/"public")),"source":url,"sourceSha256":digest(body),"sha256":digest(dest.read_bytes()),"width":w,"height":h,"alt":alt,"approval":"Existing public website asset; final rights confirmation required"}

def main():
    assert digest((ROOT/"public/brand/orchidhr-logo.webp").read_bytes())==EXPECTED,"Exact uploaded logo required"
    soup=BeautifulSoup(get(BASE+"/"),"html.parser")
    start=False
    client_urls=[]
    # Use document-order section membership plus explicit reviewed filename allowlist.
    for tag in soup.find_all(["h1","h2","h3","h4","h5","h6","img"]):
        if tag.name!="img":
            name=tag.get_text(" ",strip=True).casefold()
            if name=="our clients":start=True
            elif start:break
            continue
        if not start:continue
        u=normalize(tag.get("src") or tag.get("data-src") or "")
        variants=[u] if u else []
        for item in (tag.get("srcset") or "").split(","):
            if item.strip():
                v=normalize(item.strip().split()[0])
                if v:variants.append(v)
        for v in variants:
            if v.rsplit("/",1)[-1] in CLIENT_NAMES and v not in client_urls:
                client_urls.append(v)
                break
    print("Client section confirmed source URLs:",json.dumps(client_urls))
    photos={}
    for row in images(soup):
        for u in row["urls"]:
            for key,(prefix,alt) in PHOTO_PREFIXES.items():
                if u.rsplit("/",1)[-1].startswith(prefix) and key not in photos:photos[key]=(u,alt)
    if not client_urls: raise RuntimeError("Could not confirm client section; no guessed assets will be committed.")
    REVIEW.mkdir(parents=True,exist_ok=True)
    result={"sourcePage":BASE+"/","logo":{"path":"brand/orchidhr-logo.webp","sha256":EXPECTED,"source":"Exact owner-uploaded WebP","width":638,"height":214},"clients":[],"photos":[],"failures":[],"expectedClientCount":len(CLIENT_NAMES),"observedClientCount":len(client_urls)}
    seen=set()
    for idx,u in enumerate(client_urls,1):
        try:
            item=restore(u,f"client-{idx:02d}","client",f"Client logo {idx}")
            if item["sourceSha256"] in seen:
                (ROOT/"public"/item["path"]).unlink()
                continue
            seen.add(item["sourceSha256"])
            result["clients"].append(item)
        except Exception as e:result["failures"].append({"source":u,"error":str(e)})
    for key,(u,alt) in photos.items():
        try:result["photos"].append(restore(u,key,"photo",alt))
        except Exception as e:result["failures"].append({"source":u,"error":str(e)})
    if not result["clients"] or not any(p["id"]=="meeting" for p in result["photos"]):raise RuntimeError("Essential media recovery failed.")
    (ROOT/"content/media-manifest.json").write_text(json.dumps(result,indent=2)+"\n")
    # Contact sheet for identity/permission review; not published as marketing content.
    items=result["clients"]+result["photos"]
    sheet=Image.new("RGB",(960,((len(items)+3)//4)*165),"#f5f5f3")
    draw=ImageDraw.Draw(sheet)
    for i,item in enumerate(items):
        x,y=(i%4)*240,(i//4)*165
        draw.rectangle((x+6,y+6,x+234,y+159),fill="white",outline="#dce2d8")
        with Image.open(ROOT/"public"/item["path"]) as im:
            im=im.convert("RGBA");im.thumbnail((212,120))
            sheet.paste(im,(x+(240-im.width)//2,y+10+(120-im.height)//2),im)
        draw.text((x+14,y+136),item["id"],fill="#263d32")
    sheet.save(REVIEW/"contact-sheet.jpg",quality=92)
    (REVIEW/"manifest.json").write_text(json.dumps(result,indent=2))
    print("RESTORED",len(result["clients"]),"client images,",len(result["photos"]),"photos; failures:",json.dumps(result["failures"]))

if __name__=="__main__":main()
