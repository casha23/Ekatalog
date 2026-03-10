from django.core.management.base import BaseCommand

from apps.currencies.tasks import fetch_currency_rates


class Command(BaseCommand):
    help = 'Fetch current currency rates from NBU API and save to database'

    def handle(self, *args, **options):
        self.stdout.write('Fetching currency rates from NBU...')
        fetch_currency_rates()
        self.stdout.write(self.style.SUCCESS('Done!'))
