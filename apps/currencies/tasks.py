import logging
from datetime import date

import requests
from django.utils import timezone

from celery import shared_task

from .models import CurrencyRate

logger = logging.getLogger(__name__)

NBU_API_URL = 'https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json'


@shared_task(name='apps.currencies.tasks.fetch_currency_rates')
def fetch_currency_rates():
    today = timezone.now().date()

    try:
        response = requests.get(NBU_API_URL, timeout=30)
        response.raise_for_status()
        data = response.json()

        created_count = 0
        for item in data:
            currency_code = item.get('cc', '').upper()
            currency_name = item.get('txt', '')
            rate = item.get('rate')

            if not currency_code or rate is None:
                continue

            _, created = CurrencyRate.objects.get_or_create(
                currency_code=currency_code,
                date=today,
                defaults={
                    'currency_name': currency_name,
                    'uah_per_unit': rate,
                },
            )
            if created:
                created_count += 1

        # Also ensure UAH itself is recorded as 1.0
        CurrencyRate.objects.get_or_create(
            currency_code='UAH',
            date=today,
            defaults={
                'currency_name': 'Ukrainian Hryvnia',
                'uah_per_unit': 1,
            },
        )

        logger.info(f'Currency rates fetched: {created_count} new records for {today}')

    except requests.RequestException as e:
        logger.error(f'Failed to fetch currency rates from NBU: {e}')
    except Exception as e:
        logger.error(f'Unexpected error fetching currency rates: {e}')
