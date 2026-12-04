from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from .models import Job,Article,PageContent,Application,Enquiry,CvAccess,Notification
admin.site.site_header="OrchidHR administration"
@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display=("title","board","status","deadline","location")
    list_filter=("board","status","category","employment_type","remote")
    search_fields=("title","description","location")
    prepopulated_fields={"slug":("title",)}
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display=("title","published","updated_at")
    list_filter=("published",)
    prepopulated_fields={"slug":("title",)}
    search_fields=("title","body")
@admin.register(PageContent)
class PageAdmin(admin.ModelAdmin):
    list_display=("route","heading","published","updated_at")
    list_filter=("published",)
@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display=("id","job","name","status","consent_at")
    list_filter=("status","job")
    search_fields=("name","email")
    exclude=("cv_bytes",)
    readonly_fields=("job","name","email","phone","bio","cv_name","cv_sha256","consent_version","consent_at","download")
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
    @admin.display(description="Scanned CV (separate permission)")
    def download(self,obj):
        return format_html('<a href="{}">Download CV</a>',reverse("cv",args=[obj.pk]))
@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display=("id","kind","name","subject","status","created_at")
    list_filter=("status","kind")
    search_fields=("subject","name","email")
    readonly_fields=("kind","name","email","organisation","subject","message","consent_version","created_at")
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(CvAccess)
class AccessAdmin(admin.ModelAdmin):
    list_display=("application","actor","accessed_at")
    readonly_fields=("application","actor","accessed_at")
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display=("kind","record_id","attempts","sent_at","last_error")
    readonly_fields=("kind","record_id","created_at","sent_at","attempts","last_error")
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False
