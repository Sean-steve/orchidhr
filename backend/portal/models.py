from django.db import models
from django.utils import timezone

class Job(models.Model):
    class Status(models.TextChoices):
        DRAFT="draft","Draft"
        OPEN="open","Open"
        CLOSED="closed","Closed"
    class Board(models.TextChoices):
        PROFESSIONAL="professional","Professional"
        CASUAL="casual","Casual"
    slug=models.SlugField(max_length=200,unique=True)
    title=models.CharField(max_length=250)
    board=models.CharField(max_length=16,choices=Board.choices,default=Board.PROFESSIONAL)
    category=models.CharField(max_length=120,blank=True)
    employment_type=models.CharField(max_length=100,blank=True)
    location=models.CharField(max_length=150,blank=True)
    remote=models.BooleanField(default=False)
    description=models.TextField()
    requirements=models.TextField(blank=True)
    deadline=models.DateField(null=True,blank=True)
    status=models.CharField(max_length=10,choices=Status.choices,default=Status.DRAFT,db_index=True)
    source_url=models.URLField(blank=True,max_length=500)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self): return self.title
    @property
    def accepting(self):
        return self.status==self.Status.OPEN and self.deadline is not None and self.deadline>=timezone.localdate()

class Article(models.Model):
    slug=models.SlugField(max_length=220,unique=True)
    title=models.CharField(max_length=250)
    excerpt=models.TextField()
    body=models.TextField()
    published=models.BooleanField(default=False,db_index=True)
    source_url=models.URLField(blank=True,max_length=500)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self): return self.title

class PageContent(models.Model):
    route=models.CharField(max_length=250,unique=True,help_text="Existing public route, with leading and trailing slash.")
    heading=models.CharField(max_length=250)
    body=models.TextField(help_text="Plain text only; HTML is escaped.")
    published=models.BooleanField(default=False)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self): return self.route

class Application(models.Model):
    class Status(models.TextChoices):
        RECEIVED="received","Received"
        REVIEW="review","In review"
        SHORTLISTED="shortlisted","Shortlisted"
        CLOSED="closed","Closed"
    job=models.ForeignKey(Job,on_delete=models.PROTECT,related_name="applications")
    name=models.CharField(max_length=180)
    email=models.EmailField(max_length=254)
    phone=models.CharField(max_length=40)
    bio=models.TextField()
    cv_name=models.CharField(max_length=80)
    cv_bytes=models.BinaryField(editable=False)
    cv_sha256=models.CharField(max_length=64,editable=False)
    consent_version=models.CharField(max_length=100,editable=False)
    consent_at=models.DateTimeField(auto_now_add=True)
    status=models.CharField(max_length=20,choices=Status.choices,default=Status.RECEIVED)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["job","email"],name="unique_application_job_email")]
        permissions=[("download_cv","Can download scanned applicant CV")]
    def __str__(self): return f"Application {self.pk}"

class Enquiry(models.Model):
    kind=models.CharField(max_length=10,choices=[("contact","Contact"),("quote","Quote")])
    name=models.CharField(max_length=180)
    email=models.EmailField(max_length=254)
    organisation=models.CharField(max_length=200,blank=True)
    subject=models.CharField(max_length=200)
    message=models.TextField()
    consent_version=models.CharField(max_length=100,editable=False)
    created_at=models.DateTimeField(auto_now_add=True)
    status=models.CharField(max_length=20,choices=[("new","New"),("review","In review"),("closed","Closed")],default="new")
    def __str__(self): return f"Enquiry {self.pk}"

class CvAccess(models.Model):
    application=models.ForeignKey(Application,on_delete=models.PROTECT)
    actor=models.ForeignKey("auth.User",on_delete=models.PROTECT)
    accessed_at=models.DateTimeField(auto_now_add=True)

class Notification(models.Model):
    kind=models.CharField(max_length=20)
    record_id=models.PositiveBigIntegerField()
    created_at=models.DateTimeField(auto_now_add=True)
    sent_at=models.DateTimeField(null=True,blank=True)
    attempts=models.PositiveIntegerField(default=0)
    last_error=models.CharField(max_length=100,blank=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["kind","record_id"],name="unique_notification_record")]
