from django.contrib import admin
from django.urls import path
from portal import views
urlpatterns=[
 path("admin/",admin.site.urls),
 path("health/ready/",views.health),
 path("job-openings/",views.jobs,name="jobs"),
 path("careers-powered-by-orchidhr/",views.jobs),
 path("casual-laborers-careers/",views.casual,name="casual"),
 path("careers-powered-by-orchidhr/<slug:slug>/",views.job,name="job"),
 path("off-the-record/",views.articles,name="articles"),
 path("contact/",views.contact,name="contact"),
 path("get-quote/",views.quote,name="quote"),
 path("staff/cv/<int:pk>/",views.cv_download,name="cv"),
 path("article/<slug:slug>/",views.article,name="article"),
 path("",views.static_page),
 path("<path:route>",views.static_page),
]
