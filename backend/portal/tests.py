from datetime import timedelta
from unittest.mock import patch,Mock
from django.test import TestCase,override_settings,Client
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from .models import Job,Application,Enquiry,Notification,Article,CvAccess

@override_settings(ALLOWED_HOSTS=["testserver"],SUBMISSIONS_ENABLED=True,PRIVACY_NOTICE_URL="https://example.test/privacy/",PRIVACY_NOTICE_VERSION="test-v1")
class PortalTests(TestCase):
    def setUp(self):
        self.job=Job.objects.create(slug="test-role",title="Test role",description="Synthetic test vacancy",deadline=timezone.localdate()+timedelta(days=1),status="open",category="Design",location="Nairobi",employment_type="Full time")
    def payload(self,email="TEST@example.test"):
        return {"name":"Synthetic candidate","email":email,"phone":"0000000000","bio":"Test only","consent":"on","cv":SimpleUploadedFile("resume.pdf",b"%PDF-1.4\nsynthetic test","application/pdf")}
    def test_search_and_archive(self):
        Job.objects.create(slug="old",title="Expired role",description="test",status="open",deadline=timezone.localdate()-timedelta(days=1))
        r=self.client.get("/job-openings/",{"category":"Design","q":"Test"})
        self.assertContains(r,"Test role");self.assertNotContains(r,"Expired role")
        self.assertNotContains(self.client.get("/job-openings/",{"location":"Mombasa"}),"Test role")
    @patch("portal.forms.subprocess.run",return_value=Mock(returncode=0))
    def test_application_duplicate_and_consent(self,scan):
        path="/careers-powered-by-orchidhr/test-role/"
        self.assertEqual(self.client.post(path,self.payload()).status_code,200)
        self.assertEqual(self.client.post(path,self.payload("test@example.test")).status_code,200)
        self.assertEqual(Application.objects.count(),1);self.assertEqual(Notification.objects.count(),1)
        self.assertEqual(Application.objects.get().consent_version,"test-v1")
        bad=self.payload("other@example.test");bad.pop("consent")
        self.client.post(path,bad)
        self.assertEqual(Application.objects.count(),1)
    @patch("portal.forms.subprocess.run",side_effect=OSError("scanner unavailable"))
    def test_scan_unavailable_fails_closed(self,scan):
        self.client.post("/careers-powered-by-orchidhr/test-role/",self.payload())
        self.assertEqual(Application.objects.count(),0)
    def test_closed_job_no_submission(self):
        self.job.deadline=timezone.localdate()-timedelta(days=1);self.job.save()
        self.assertEqual(self.client.post("/careers-powered-by-orchidhr/test-role/",self.payload()).status_code,403)
    def test_disabled_enquiry_and_csrf(self):
        payload={"name":"Synthetic","email":"test@example.test","subject":"Test","message":"Test","consent":"on"}
        with override_settings(SUBMISSIONS_ENABLED=False):
            self.assertEqual(self.client.post("/contact/",payload).status_code,403)
        self.assertEqual(Client(enforce_csrf_checks=True).post("/contact/",payload).status_code,403)
        self.assertEqual(self.client.post("/get-quote/",payload).status_code,200)
        self.assertEqual(Enquiry.objects.count(),1);self.assertEqual(Notification.objects.count(),1)
    @patch("portal.forms.subprocess.run",return_value=Mock(returncode=0))
    def test_private_cv_permission_and_log(self,scan):
        self.client.post("/careers-powered-by-orchidhr/test-role/",self.payload())
        path=f"/staff/cv/{Application.objects.get().pk}/"
        self.assertEqual(self.client.get(path).status_code,403)
        user=get_user_model().objects.create_user("reviewer",password="synthetic-password-123",is_staff=True)
        self.client.force_login(user)
        self.assertEqual(self.client.get(path).status_code,403)
        user.user_permissions.set(Permission.objects.filter(content_type__app_label="portal",codename__in=["view_application","download_cv"]))
        response=self.client.get(path)
        self.assertEqual(response.status_code,200);self.assertIn("attachment",response["Content-Disposition"])
        self.assertEqual(CvAccess.objects.count(),1)
    def test_draft_article_hidden(self):
        Article.objects.create(slug="draft",title="Draft secret",excerpt="test",body="test")
        self.assertNotContains(self.client.get("/off-the-record/"),"Draft secret")
        self.assertEqual(self.client.get("/article/draft/").status_code,404)
