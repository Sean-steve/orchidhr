from pathlib import Path
from urllib.parse import urlsplit
import mimetypes
from django.conf import settings
from django.contrib.auth.decorators import permission_required
from django.db import transaction, connection
from django.db.models import Q
from django.http import Http404,HttpResponse,FileResponse,JsonResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html
from django.views.decorators.http import require_http_methods,require_GET
from django.views.decorators.cache import never_cache
from django.core.paginator import Paginator
from .models import Job,Article,Application,Enquiry,PageContent,CvAccess,Notification
from .forms import ApplicationForm,EnquiryForm

LEGACY="https://orchidhr.co.ke"
def enabled():
    u=urlsplit(settings.PRIVACY_NOTICE_URL)
    return settings.SUBMISSIONS_ENABLED and bool(settings.PRIVACY_NOTICE_VERSION) and u.scheme=="https" and bool(u.netloc) and not u.username and not u.password
@require_GET
def health(request):
    try:
        with connection.cursor() as c: c.execute("SELECT 1");c.fetchone()
        return JsonResponse({"ready":True})
    except Exception: return JsonResponse({"ready":False},status=503)

def render_portal(request,template,context):
    response=render(request,template,context)
    response["X-Robots-Tag"]="noindex, nofollow"
    return response

@require_GET
def static_page(request,route=""):
    # Preserve a published article's original single-segment path.
    if route.endswith("/") and "/" not in route.rstrip("/"):
        a=Article.objects.filter(slug=route.rstrip("/"),published=True).first()
        if a: return render_portal(request,"portal/article.html",{"article":a})
    root=settings.SITE_DIST.resolve()
    candidate=(root/route).resolve()
    if not candidate.is_relative_to(root): raise Http404
    if candidate.is_dir(): candidate=candidate/"index.html"
    if not candidate.is_file() or candidate.suffix.lower() not in {".html",".css",".js",".png",".webp",".jpg",".jpeg",".svg",".ico",".txt",".xml"}: raise Http404
    if candidate.suffix==".html":
        html=candidate.read_text(encoding="utf-8")
        path="/"+route.strip("/")+"/" if route.strip("/") else "/"
        supplement=PageContent.objects.filter(route=path,published=True).first()
        if supplement:
            block=format_html('<section class="wrap section"><h2>{}</h2><p style="white-space:pre-line">{}</p></section>',supplement.heading,supplement.body)
            html=html.replace("</main>",str(block)+"</main>",1)
        response=HttpResponse(html,content_type="text/html; charset=utf-8")
    else:
        response=FileResponse(candidate.open("rb"),content_type=mimetypes.guess_type(candidate.name)[0] or "application/octet-stream")
    response["X-Robots-Tag"]="noindex, nofollow"
    return response

def board(request,kind):
    q=Job.objects.filter(board=kind,status=Job.Status.OPEN,deadline__gte=timezone.localdate()).order_by("deadline","id")
    options={field:list(q.exclude(**{field:""}).values_list(field,flat=True).order_by(field).distinct()) for field in ("category","employment_type","location")}
    keyword=request.GET.get("q","")[:150]
    if keyword: q=q.filter(Q(title__icontains=keyword)|Q(description__icontains=keyword)|Q(requirements__icontains=keyword))
    for field in options:
        value=request.GET.get(field,"")[:150]
        if value: q=q.filter(**{field:value})
    if request.GET.get("remote")=="1": q=q.filter(remote=True)
    params=request.GET.copy();params.pop("page",None)
    return render_portal(request,"portal/jobs.html",{"jobs":Paginator(q,12).get_page(request.GET.get("page")),"options":options,"keyword":keyword,"params":params.urlencode(),"casual":kind==Job.Board.CASUAL,"legacy":LEGACY+("/casual-laborers-careers/" if kind==Job.Board.CASUAL else "/job-openings/")})
@require_GET
def jobs(request): return board(request,Job.Board.PROFESSIONAL)
@require_GET
def casual(request): return board(request,Job.Board.CASUAL)
@never_cache
@require_http_methods(["GET","POST"])
def job(request,slug):
    j=get_object_or_404(Job.objects.exclude(status=Job.Status.DRAFT),slug=slug) if Job.objects.exclude(status=Job.Status.DRAFT).filter(slug=slug).exists() else None
    if not j:
        if request.method=="GET": return static_page(request,"careers-powered-by-orchidhr/"+slug+"/")
        raise Http404
    active=enabled() and j.accepting
    form=ApplicationForm(request.POST or None,request.FILES or None)
    if request.method=="POST":
        if not active: return HttpResponse("Applications are not accepting submissions.",status=403)
        if form.is_valid():
            with transaction.atomic():
                locked=Job.objects.select_for_update().get(pk=j.pk)
                if not locked.accepting: return HttpResponse("Applications are closed.",status=409)
                values=form.cleaned_data
                data,ext,digest=values["cv"]
                app,created=Application.objects.get_or_create(job=locked,email=values["email"],defaults={"name":values["name"],"phone":values["phone"],"bio":values["bio"],"cv_name":"resume"+ext,"cv_bytes":data,"cv_sha256":digest,"consent_version":settings.PRIVACY_NOTICE_VERSION})
                if created: Notification.objects.create(kind="application",record_id=app.pk)
            return render_portal(request,"portal/receipt.html",{"title":"Thank you","message":"Your submission has been processed. The recruitment team will review applications according to its process."})
    return render_portal(request,"portal/job.html",{"job":j,"form":form,"active":active,"privacy_url":settings.PRIVACY_NOTICE_URL})

@require_GET
def articles(request):
    return render_portal(request,"portal/articles.html",{"articles":Article.objects.filter(published=True).order_by("-updated_at"),"legacy":LEGACY+"/off-the-record/"})
@require_GET
def article(request,slug):
    return render_portal(request,"portal/article.html",{"article":get_object_or_404(Article,published=True,slug=slug)})

@never_cache
@require_http_methods(["GET","POST"])
def enquiry(request,kind):
    active=enabled()
    form=EnquiryForm(request.POST or None)
    if request.method=="POST":
        if not active: return HttpResponse("Submissions are disabled.",status=403)
        if form.is_valid():
            values={k:v for k,v in form.cleaned_data.items() if k not in {"consent","website"}}
            with transaction.atomic():
                item=Enquiry.objects.create(kind=kind,consent_version=settings.PRIVACY_NOTICE_VERSION,**values)
                Notification.objects.create(kind="enquiry",record_id=item.pk)
            return render_portal(request,"portal/receipt.html",{"title":"Thank you","message":"Your enquiry has been recorded for our team."})
    return render_portal(request,"portal/enquiry.html",{"form":form,"active":active,"privacy_url":settings.PRIVACY_NOTICE_URL,"quote":kind=="quote","legacy":LEGACY+("/get-quote/" if kind=="quote" else "/contact/")})
def contact(request): return enquiry(request,"contact")
def quote(request): return enquiry(request,"quote")

@never_cache
@require_GET
@permission_required(("portal.view_application","portal.download_cv"),raise_exception=True)
def cv_download(request,pk):
    if not request.user.is_staff: return HttpResponse("Forbidden",status=403)
    item=get_object_or_404(Application,pk=pk)
    CvAccess.objects.create(application=item,actor=request.user)
    response=HttpResponse(bytes(item.cv_bytes),content_type="application/octet-stream")
    response["Content-Disposition"]='attachment; filename="'+item.cv_name+'"'
    response["Cache-Control"]="private, no-store"
    response["X-Content-Type-Options"]="nosniff"
    return response
