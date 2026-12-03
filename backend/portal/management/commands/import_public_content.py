import json
from django.core.management.base import BaseCommand
from django.conf import settings
from portal.models import Job,Article
class Command(BaseCommand):
    help="Import source references as unpublished drafts; never overwrite editorial or recruitment decisions."
    def handle(self,*args,**options):
        content=json.loads((settings.ROOT/"content/parity.json").read_text())
        for j in content["jobs"]:
            Job.objects.get_or_create(slug=j["path"].strip("/").split("/")[-1],defaults={"title":j["title"],"description":"Review and migrate the complete description from the source URL before publishing.","source_url":j["source"],"status":"draft"})
        f=content["editorial"]["featured"]
        Article.objects.get_or_create(slug=f["path"].strip("/"),defaults={"title":f["title"],"excerpt":f["summary"],"body":"","source_url":f["source"],"published":False})
        self.stdout.write(self.style.SUCCESS("Public source references imported as drafts. Review complete content, deadlines and permissions before publishing."))
