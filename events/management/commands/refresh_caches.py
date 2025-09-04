from django.core.management.base import BaseCommand
from django.utils import timezone
class Command(BaseCommand):
    help = 'Placeholder to refresh cached weather/venues.'
    def handle(self, *args, **opts):
        self.stdout.write(self.style.SUCCESS(f'Refresh complete at {timezone.now()}'))
