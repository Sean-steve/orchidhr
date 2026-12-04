from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial=True
    dependencies=[migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
      migrations.CreateModel(name="Job",fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
        ("slug",models.SlugField(max_length=200,unique=True)),("title",models.CharField(max_length=250)),
        ("board",models.CharField(choices=[("professional","Professional"),("casual","Casual")],default="professional",max_length=16)),
        ("category",models.CharField(blank=True,max_length=120)),("employment_type",models.CharField(blank=True,max_length=100)),("location",models.CharField(blank=True,max_length=150)),("remote",models.BooleanField(default=False)),("description",models.TextField()),("requirements",models.TextField(blank=True)),("deadline",models.DateField(blank=True,null=True)),("status",models.CharField(choices=[("draft","Draft"),("open","Open"),("closed","Closed")],db_index=True,default="draft",max_length=10)),("source_url",models.URLField(blank=True,max_length=500)),("created_at",models.DateTimeField(auto_now_add=True)),("updated_at",models.DateTimeField(auto_now=True))]),
      migrations.CreateModel(name="Article",fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("slug",models.SlugField(max_length=220,unique=True)),("title",models.CharField(max_length=250)),("excerpt",models.TextField()),("body",models.TextField()),("published",models.BooleanField(db_index=True,default=False)),("source_url",models.URLField(blank=True,max_length=500)),("updated_at",models.DateTimeField(auto_now=True))]),
      migrations.CreateModel(name="PageContent",fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("route",models.CharField(help_text="Existing public route, with leading and trailing slash.",max_length=250,unique=True)),("heading",models.CharField(max_length=250)),("body",models.TextField(help_text="Plain text only; HTML is escaped.")),("published",models.BooleanField(default=False)),("updated_at",models.DateTimeField(auto_now=True))]),
      migrations.CreateModel(name="Application",fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("name",models.CharField(max_length=180)),("email",models.EmailField(max_length=254)),("phone",models.CharField(max_length=40)),("bio",models.TextField()),("cv_name",models.CharField(max_length=80)),("cv_bytes",models.BinaryField(editable=False)),("cv_sha256",models.CharField(editable=False,max_length=64)),("consent_version",models.CharField(editable=False,max_length=100)),("consent_at",models.DateTimeField(auto_now_add=True)),("status",models.CharField(choices=[("received","Received"),("review","In review"),("shortlisted","Shortlisted"),("closed","Closed")],default="received",max_length=20)),("job",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="applications",to="portal.job"))],options={"permissions":[("download_cv","Can download scanned applicant CV")]}),
      migrations.AddConstraint(model_name="application",constraint=models.UniqueConstraint(fields=("job","email"),name="unique_application_job_email")),
      migrations.CreateModel(name="Enquiry",fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("kind",models.CharField(choices=[("contact","Contact"),("quote","Quote")],max_length=10)),("name",models.CharField(max_length=180)),("email",models.EmailField(max_length=254)),("organisation",models.CharField(blank=True,max_length=200)),("subject",models.CharField(max_length=200)),("message",models.TextField()),("consent_version",models.CharField(editable=False,max_length=100)),("created_at",models.DateTimeField(auto_now_add=True)),("status",models.CharField(choices=[("new","New"),("review","In review"),("closed","Closed")],default="new",max_length=20))]),
      migrations.CreateModel(name="CvAccess",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("accessed_at",models.DateTimeField(auto_now_add=True)),("actor",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,to=settings.AUTH_USER_MODEL)),("application",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,to="portal.application"))]),
      migrations.CreateModel(name="Notification",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("kind",models.CharField(max_length=20)),("record_id",models.PositiveBigIntegerField()),("created_at",models.DateTimeField(auto_now_add=True)),("sent_at",models.DateTimeField(blank=True,null=True)),("attempts",models.PositiveIntegerField(default=0)),("last_error",models.CharField(blank=True,max_length=100))]),
      migrations.AddConstraint(model_name="notification",constraint=models.UniqueConstraint(fields=("kind","record_id"),name="unique_notification_record")),
    ]
