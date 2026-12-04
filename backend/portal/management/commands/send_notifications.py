from django.core.management.base import BaseCommand,CommandError
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from portal.models import Notification
class Command(BaseCommand):
    help="Deliver staff notifications without including applicant or enquiry personal information."
    def handle(self,*args,**options):
        if not settings.NOTIFY_EMAIL or not settings.DEFAULT_FROM_EMAIL:
            raise CommandError("Configure notification recipient and sender before sending.")
        for pk in list(Notification.objects.filter(sent_at__isnull=True,attempts__lt=10).order_by("id").values_list("id",flat=True)[:30]):
            with transaction.atomic():
                item=Notification.objects.select_for_update(skip_locked=True).filter(pk=pk,sent_at__isnull=True,attempts__lt=10).first()
                if not item: continue
                item.attempts+=1
                try:
                    count=send_mail("New OrchidHR submission","A new "+item.kind+" is available in the authenticated OrchidHR administration dashboard.",settings.DEFAULT_FROM_EMAIL,[settings.NOTIFY_EMAIL],fail_silently=False)
                    if count!=1: raise RuntimeError("Delivery failed")
                    item.sent_at=timezone.now();item.last_error=""
                except Exception as exc:
                    item.last_error=type(exc).__name__
                item.save(update_fields=["attempts","sent_at","last_error"])
