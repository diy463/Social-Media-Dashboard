from django.core.management.base import BaseCommand
from django.utils import timezone
from social.models import Story

class Command(BaseCommand):
    help = 'Delete expired stories'

    def handle(self, *args, **kwargs):
        expired = Story.objects.filter(expires_at__lte=timezone.now())
        count = expired.count()
        expired.delete()
        self.stdout.write(f"Deleted {count} expired stories")
