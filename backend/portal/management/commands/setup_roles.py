from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group,Permission
class Command(BaseCommand):
    help="Create least-privilege OrchidHR staff role groups; assign individual staff separately."
    def handle(self,*args,**options):
        for name,codes in {
          "Content editors":["view_article","add_article","change_article","view_pagecontent","add_pagecontent","change_pagecontent"],
          "Recruiters":["view_job","add_job","change_job","view_application","change_application","download_cv"],
          "Enquiry team":["view_enquiry","change_enquiry"],
          "Privacy auditors":["view_cvaccess","view_notification"]
        }.items():
            group,_=Group.objects.get_or_create(name=name)
            group.permissions.set(Permission.objects.filter(content_type__app_label="portal",codename__in=codes))
        self.stdout.write("Roles configured; no user accounts or passwords created.")
